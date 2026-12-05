"""Versioned lifecycle documents over the existing Markdown network."""

import re
from datetime import date
from graphlib import CycleError, TopologicalSorter
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from uuid import uuid4

from . import documentation
from .core import Error, bundled, check, parse_yaml, read_yaml, validator, yaml_text


SCHEMA = "lifecycle-v1"
CLASSIFICATION = "lifecycle-classification-v1"
EXPORT_VERSION = 1
STEMS = {"milestone": None, "feature": None, "subtask": None, "prompt": "PROMPT", "progress": "PROGRESS",
         "prompt_fragment": "FRAG", "prompt_synthesis": "SUMMARY",
         "technical_design": "DESIGN", "specification": "SPEC", "request": "REQ",
         "audit": "AUD", "tests": "TEST", "validation": "VAL", "migration_report": "MIG"}
COLLECTIONS = {"specification": "specifications", "request": "requests", "audit": "audits", "tests": "tests",
               "prompt_fragment": "prompts",
               "validation": "validations", "migration_report": "migrations"}
IMMUTABLE = {"id", "type", "owner", "schema_version", "created_on", "updated_on", "legacy_source",
             "prompt_role", "sequence", "origin", "source_sha256", "scopes", "moved_from"}


def metadata(data: dict) -> dict:
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        raise Error("Unsupported lifecycle document schema_version")
    check(SCHEMA, data, "lifecycle front matter")
    for tag in data["tags"]:
        documentation.tag_name(tag)
    kind, owner, key = data["type"], data["owner"], data["id"]
    stem = STEMS[kind]
    expected = owner if stem is None else f"{owner}:{stem}"
    expected = re.escape(expected) + (r"-[A-F0-9]{16}" if kind in COLLECTIONS else "")
    if kind == "prompt" and "prompt_role" in data:
        from .prompt_records import normalize_scope

        if owner != "PROJECT" and normalize_scope(owner) != owner:
            raise Error("Prompt record scope must use three-digit identifiers")
        expected = r"PRM-[A-F0-9]{64}"
    elif owner == "PROJECT" and not (kind == "specification" and "legacy_source" in data):
        raise Error("This lifecycle document type requires a milestone or feature owner")
    if (not re.fullmatch(expected, key)
            or kind == "milestone" and "-" in owner
            or kind == "feature" and ("-F" not in owner or "-ST" in owner)
            or kind == "subtask" and "-ST" not in owner):
        raise Error("Lifecycle document ID does not match its owner and type")
    if data.get("updated_on", "9999-12-31") < data.get("created_on", ""):
        raise Error("Document updated_on precedes created_on")
    if kind == "tests" and "executed" in data:
        if data["executed"] != data["passed"] + data["failed"]:
            raise Error("Tests executed must equal passed plus failed; skipped tests were not executed")
        result = data.get("result")
        if ((result == "passed" and (not data["passed"] or data["failed"]))
                or (result == "failed" and not data["failed"])
                or (result == "not_run" and data["executed"])):
            raise Error("Test counts contradict the recorded result")
    return data


def register(operations, action):
    new = action(operations, "create", "preview or create a lifecycle document")
    new.add_argument("type", choices=[kind for kind in STEMS if kind not in {"subtask", "prompt_fragment", "prompt_synthesis"}])
    new.add_argument("--owner", required=True)
    new.add_argument("--title", required=True)
    new.add_argument("--summary")
    new.add_argument("--metadata-file", type=Path, help="structured YAML/JSON metadata for a report")
    new.add_argument("--body-file", type=Path, help="document Markdown body")
    new.add_argument("--apply", action="store_true")
    get = action(operations, "get", "resolve a structured lifecycle document")
    get.add_argument("id")
    get.add_argument("--body", action="store_true")
    update = action(operations, "set", "update metadata without editing the Markdown body")
    update.add_argument("id")
    update.add_argument("metadata", help="JSON object of the properties to update")
    update.add_argument("--apply", action="store_true")
    export = action(operations, "export", "export structured lifecycle metadata")
    export.add_argument("--type", choices=STEMS)
    export.add_argument("--status")
    export.add_argument("--owner")
    export.add_argument("--category")
    export.add_argument("--field", action="append")
    schema = action(operations, "schema", "show the versioned lifecycle metadata contract")
    schema.add_argument("type", choices=STEMS)


def project_issues(roadmap, records):
    from .prompt_records import normalize_scope, sequence_owner
    from .roadmap_structure import definition

    owners = roadmap.milestones.keys() | roadmap.features.keys()
    for path, data in records.values():
        if data["type"] == "subtask" and sequence_owner(data["owner"]) in owners:
            owners.add(data["owner"])
    prompt_owners = {"PROJECT", *(normalize_scope(owner) for owner in owners)}
    project = roadmap.project
    path = project.path(f"{project.logical('configuration')}/lifecycle.yml")
    if path.exists():
        try:
            settings = read_yaml(path)
            check(CLASSIFICATION, settings, path.name)
        except Error as exc:
            return [documentation.issue("lifecycle-classification-invalid", str(exc), path.relative_to(project.root).as_posix())]
    else:
        settings = {}
    properties = validator(CLASSIFICATION).schema["properties"]
    categories = set(properties["categories"]["default"]) | set(settings.get("categories", []))
    components = set(settings.get("components", []))
    graph = TopologicalSorter()
    issues = []
    numbers = set()
    references = {}
    for _, data in records.values():
        if data.get("prompt_role") == "reference":
            references.setdefault(data["relations"][0]["target"], []).append(data["owner"])
    for key, (path, data) in records.items():
        if data["type"] not in STEMS:
            continue
        if "sequence" in data:
            number = (data["type"], sequence_owner(data["owner"]), data["sequence"])
            if number in numbers:
                issues.append(documentation.issue("duplicate-document-number", "Document number is already assigned", path))
            numbers.add(number)
        if "prompt_role" in data:
            owner = data["owner"]
            if owner not in prompt_owners or any(scope not in prompt_owners for scope in data.get("scopes", [])):
                issues.append(documentation.issue("unknown-lifecycle-owner", "Unknown prompt scope", path))
            if data["prompt_role"] == "reference":
                target = records.get(data["relations"][0]["target"], (None, {}))[1]
                if target.get("prompt_role") != "original" or owner not in target.get("scopes", []):
                    issues.append(documentation.issue("invalid-prompt-reference", "Reference must target its original", path))
            elif data["prompt_role"] == "original":
                expected = sorted(set(data["scopes"]) - {owner})
                if sorted(references.get(key, [])) != expected:
                    issues.append(documentation.issue("incomplete-prompt-record", "Missing or duplicated prompt references", path))
                with project.require(f"{project.logical('documentation')}/{path}").open("rb") as stream:
                    documentation.read_front_matter(stream)
                    body = stream.read()
                if not body.startswith(b"\n") or sha256(body[1:]).hexdigest() != data["source_sha256"]:
                    issues.append(documentation.issue("changed-prompt-source", "Original prompt bytes differ from checksum", path))
        elif data["owner"] not in owners and not (data["owner"] == "PROJECT" and "legacy_source" in data):
            issues.append(documentation.issue("unknown-lifecycle-owner", f"Unknown roadmap owner {data['owner']}", path))
        if roadmap.native and data["type"] == "subtask" and (
            f"{project.logical('documentation')}/{path}" != definition(project, key)
            or {"type": "depends_on", "target": sequence_owner(key)} not in data["relations"]
        ):
            issues.append(documentation.issue("invalid-subtask-definition", "Subtask path or parent differs from its ID", path))
        if data["type"] == "prompt_fragment":
            original = records.get(data["fragment_of"], (None, {}))[1]
            if original.get("prompt_role") != "original" or not any(
                edge["target"] == data["fragment_of"] for edge in data["relations"]
            ):
                issues.append(documentation.issue("invalid-prompt-fragment", "Fragment must link to its original", path))
        if data["type"] == "prompt_synthesis":
            from .prompt_records import folder

            expected = f"{folder(project, data['owner'])}/prompt.md"
            if f"{project.logical('documentation')}/{path}" != expected:
                issues.append(documentation.issue("invalid-synthesis-path", "Expected prompt.md at the scope root", path))
        if "category" in data and data["category"] not in categories:
            issues.append(documentation.issue("lifecycle-unknown-category", f"Unknown category {data['category']}", path))
        for component in sorted(set(data.get("components", [])) - components):
            issues.append(documentation.issue("lifecycle-unknown-component", f"Unknown component {component}", path))
        graph.add(key, *(rel["target"] for rel in data["relations"] if rel["type"] == "depends_on"))
    try:
        graph.prepare()
    except CycleError as exc:
        chain = exc.args[1]
        issues.append(documentation.issue("lifecycle-dependency-cycle", "Dependency cycle: " + " -> ".join(chain)))
    return issues


def records(project):
    root = project.path(project.logical("documentation"))
    if not root.exists():
        return {}, []
    scanned, issues = documentation.scan(root, project.data["project"]["id"])
    return scanned, [item for item in issues if item["severity"] == "error"]


def path_for(project, owner, stem):
    from .prompt_records import folder

    return f"{folder(project, owner)}/{stem}.md"


def location(project, kind, owner, token=None):
    stem = STEMS[kind]
    if kind in COLLECTIONS:
        stem = f"{stem}-{token or uuid4().hex[:16].upper()}"
    filename = stem or owner.rsplit("-", 1)[-1]
    if kind in COLLECTIONS:
        filename = f"{COLLECTIONS[kind]}/{filename}"
    return (f"{owner}:{stem}" if stem else owner), path_for(project, owner, filename)


def draft(kind, owner, key, title, summary=None, **extra):
    contract = validator(SCHEMA).schema
    return metadata({
        **{name: rule["default"] for name, rule in contract["properties"].items() if "default" in rule},
        "schema_version": 1, "id": key, "type": kind, "owner": owner, "title": title, "summary": summary or title,
        "created_on": date.today().isoformat(), **extra,
    })


def export_documents(project, indexed, *, kind=None, status=None, owner=None, category=None, fields=None):
    root = project.logical("documentation")
    return [
        {"path": f"{root}/{relative}", "metadata": data if not fields else
         {key: data[key] for key in fields if key in data}}
        for _, (relative, data) in sorted(indexed.items())
        if data["type"] in STEMS and (kind is None or data["type"] == kind)
        and (status is None or data["status"] == status) and (owner is None or data.get("owner") == owner)
        and (category is None or data.get("category") == category)
    ]


def create(arguments, roadmap, indexed):
    from .prompt_records import folder, normalize_scope, numbered_name, sequence_owner

    project = roadmap.project
    kind, owner = arguments.type, arguments.owner
    if roadmap.native:
        owner = normalize_scope(owner)
    owners = roadmap.milestones.keys() | roadmap.features.keys() | {
        row["id"] for _, row in indexed.values() if row["type"] == "subtask"}
    if owner not in owners:
        raise Error(f"Unknown roadmap owner {arguments.owner}")
    key, relative = location(project, kind, owner)
    extra = {}
    if roadmap.native:
        if kind in {"milestone", "feature"}:
            raise Error("Use blueprint roadmap add to create a canonical definition")
        if kind == "prompt":
            raise Error("Use blueprint roadmap record-prompt to keep the request intact")
        stem = relative.rsplit("/", 1)[-1]
        if kind in {"tests", "audit"}:
            prefix = "T" if kind == "tests" else "A"
            scope = sequence_owner(owner)
            numbers = []
            for path, row in indexed.values():
                if row["type"] != kind or sequence_owner(row["owner"]) != scope:
                    continue
                match = re.match(rf"{scope}-{prefix}([0-9]{{3}})-", path.rsplit("/", 1)[-1])
                numbers.append(row.get("sequence", int(match[1]) if match else 0))
            number = max(numbers, default=0) + 1
            if number > 999:
                raise Error(f"Document sequence exhausted for {scope}")
            extra["sequence"] = number
            stem = numbered_name(owner, prefix, number, arguments.title)
        else:
            stem = f"{owner}-{stem.lower()}"
        collection = COLLECTIONS.get(kind)
        relative = f"{folder(project, owner)}/{collection + '/' if collection else ''}{stem}"
    data = draft(kind, owner, key, arguments.title, arguments.summary, **extra)
    if arguments.metadata_file:
        supplied = read_yaml(arguments.metadata_file)
        if not isinstance(supplied, dict) or supplied.keys() & IMMUTABLE:
            raise Error("Metadata file must contain only editable properties")
        data = metadata(data | supplied)
    if any(edge["target"] not in indexed for edge in data["relations"]):
        raise Error("Relations must target existing documents")
    path = project.path(relative)
    if data["id"] in indexed or path.exists():
        raise Error(f"Lifecycle document already exists: {data['id']}")
    if arguments.body_file:
        body = arguments.body_file.read_bytes()
        body.decode("utf-8")
    else:
        template = bundled(f".blueprint/templates/lifecycle/{kind}.md").read_text(encoding="utf-8")
        body = template.replace("{{title}}", data["title"]).encode("utf-8")
    rendered = f"---\n{yaml_text(data)}---\n\n".encode("utf-8") + body
    if arguments.apply:
        from .doc_network import Change, apply

        apply(project, [Change(relative, None, rendered)])
    return {"ok": True, "plan": not arguments.apply, "path": relative, "metadata": data}


def update(arguments, roadmap, indexed, relative, data):
    project = roadmap.project
    path = f"{project.logical('documentation')}/{relative}"
    edits = parse_yaml(arguments.metadata, "metadata update")
    if not isinstance(edits, dict) or any(not isinstance(key, str) or key in IMMUTABLE for key in edits):
        raise Error("Expected a mapping of editable metadata properties")
    new = data | edits
    changed = new != data
    if changed:
        new["updated_on"] = date.today().isoformat()
    metadata(new)
    local = indexed.keys() - {data["id"]}
    if any(relation["target"] not in local for relation in new["relations"]):
        raise Error("Relations must target existing documents other than this document")
    issues = []
    if "planning" in edits:
        roadmap = roadmap.with_planning(data["type"], data["id"], new["planning"])
        issues.extend(roadmap.issues())
    issues.extend(project_issues(roadmap, indexed | {data["id"]: (relative, new)}))
    if issues:
        return {"ok": False, "issues": issues}
    file = project.require(path)
    before = file.read_bytes()
    with BytesIO(before) as contents:
        header = documentation.read_front_matter(contents)
        if header is None or documentation.document_metadata(header) != data:
            raise Error(f"File changed during metadata update: {path}")
        body = contents.read()
    if arguments.apply and changed:
        from .doc_network import Change, apply

        apply(project, [Change(path, before, f"---\n{yaml_text(new)}---\n".encode("utf-8") + body)])
    return {"ok": True, "plan": not arguments.apply, "changed": changed, "path": path, "metadata": new}


def execute(arguments, roadmap):
    if arguments.operation == "schema":
        schema = validator(SCHEMA).schema
        properties = schema["properties"] | {"type": {"const": arguments.type}}
        return {"ok": True, "type": arguments.type, "schema": schema | {"properties": properties}}
    project = roadmap.project
    indexed, issues = records(project)
    issues.extend(project_issues(roadmap, indexed))
    if issues:
        return {"ok": False, "issues": issues}
    if arguments.operation == "create":
        return create(arguments, roadmap, indexed)
    if arguments.operation == "export":
        documents = export_documents(project, indexed, kind=arguments.type, status=arguments.status,
                                     owner=arguments.owner, category=arguments.category, fields=arguments.field)
        return {"ok": True, "schema_version": EXPORT_VERSION, "documents": documents}
    relative, data = indexed.get(arguments.id, (None, {}))
    if data.get("type") not in STEMS:
        raise Error(f"Unknown lifecycle document: {arguments.id}")
    path = f"{project.logical('documentation')}/{relative}"
    if arguments.operation == "set":
        return update(arguments, roadmap, indexed, relative, data)
    result = {"path": path, "metadata": data}
    if arguments.body:
        with BytesIO(project.require(path).read_bytes()) as contents:
            header = documentation.read_front_matter(contents)
            if header is None or documentation.document_metadata(header) != data:
                raise Error(f"File changed during metadata lookup: {path}")
            result["body"] = contents.read().decode("utf-8")
    return {"ok": True, "schema_version": EXPORT_VERSION, "document": result}
