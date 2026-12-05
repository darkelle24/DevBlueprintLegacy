"""Canonical roadmap definitions, loaded in both worktrees and Git snapshots."""

import posixpath
import re
from codecs import getincrementaldecoder
from collections import defaultdict
from hashlib import sha256
from html import escape as escape_html, unescape as unescape_html
from io import BytesIO
from urllib.parse import quote, unquote

from . import changelog, documentation, lifecycle, prompt_records
from .core import Error, check, git, parse_yaml, yaml_text
from .distribution import apply_changes, current_bytes


GROUPS = {"milestone": "milestones", "feature": "features"}
MARKDOWN_LINK = re.compile(
    r"(?P<literal>(?:(?<=\n\n)|(?<=\r\n\r\n)|\A)(?:^(?: {4}|\t)[^\r\n]*(?:\r?\n|$))+"
    r"|(?:^ {0,3}(?:>[ \t]?)+(?: {4}|\t)[^\r\n]*(?:\r?\n|$))+"
    r"|(?i:<(?P<raw>pre|code|script|style|textarea)\b[^<>]*>.*?</(?P=raw)[ \t]*>)"
    r"|^<!-- blueprint:(?P<section>tags|relations|backlinks|tag-index|roadmap):start -->"
    r".*?^<!-- blueprint:(?P=section):end -->|<!--.*?-->"
    r"|(?<![\\`])(?P<ticks>`+)(?!`).*?(?<!`)(?P=ticks)(?!`))"
    r"|(?P<html>(?<!\\)(?:\\\\)*(?i:<(?:(?P<anchor_tag>a)|img)\b"
    r"(?:\s+[\w:.-]+(?:\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s\"'=<>\x60]+))?)*?"
    r"\s+(?(anchor_tag)href|src)\s*=\s*))"
    r"(?:(?P<quote>[\"'])(?P<html_url>[^<>\"'\r\n]+)(?P=quote)"
    r"|(?P<html_bare>[^<>\s\"'=`]+)(?=[\s>]))"
    r"|(?P<open>(?<!\\)(?:\\\\)*\[(?:\\.|[^\\\[\]\r\n]|\[(?:\\.|[^\\\[\]\r\n])*\])*\]\([ \t]*"
    r"|^ {0,3}\[(?:\\.|[^\]\r\n])+\]:[ \t]*)"
    r"(?P<url><[^<>\r\n]+>|(?:\\[() ]|\([^()\s]*\)|[^\\\s<>()])+)(?=[\s)]|$)",
    re.M | re.S,
)
FENCE = re.compile(r"^(?: {0,3}>[ \t]?)* {0,3}(?P<marker>`{3,}|~{3,})(?P<tail>[^\r\n]*)", re.M)
GENERATED = re.compile(rb"^<!-- blueprint:(tags|relations|backlinks|roadmap):start -->.*?^<!-- blueprint:\1:end -->\r?\n?", re.M | re.S)


def definition(project, key, **options):
    return f"{prompt_records.folder(project, key, **options)}/{key}.md"


def register(operations, action):
    new = action(operations, "add", "add a milestone, feature or subtask to the canonical roadmap")
    new.add_argument("type", choices=[*GROUPS, "subtask"])
    new.add_argument("--parent")
    new.add_argument("--title", required=True)
    new.add_argument("--short-description", help="use this description for the milestone or feature directory")
    new.add_argument("--objective", required=True)
    new.add_argument("--criterion", action="append", required=True)
    new.add_argument("--related", action="append", default=[])
    new.add_argument("--apply", action="store_true")


def add(roadmap, arguments):
    from .roadmap import source

    project = roadmap.project
    if roadmap.configured and not roadmap.native:
        raise Error("Migrate the existing roadmap before adding canonical definitions")
    indexed, issues = lifecycle.records(project)
    if issues:
        raise Error("Resolve document issues before adding a definition", result={"issues": issues})
    kind = arguments.type
    parent = prompt_records.normalize_scope(arguments.parent) if arguments.parent else None
    parents = {"milestone": {None}, "feature": roadmap.milestones,
               "subtask": roadmap.milestones.keys() | roadmap.features.keys()}[kind]
    if parent not in parents:
        raise Error("The requested parent does not exist or is invalid for this type")
    prefix = {"milestone": "M", "feature": f"{parent}-F", "subtask": f"{parent}-ST"}[kind]
    taken = [int(key[len(prefix):]) for key in indexed.keys() | roadmap.milestones.keys() | roadmap.features.keys()
             if key.startswith(prefix) and re.fullmatch(r"[0-9]{3}", key[len(prefix):])]
    number = max(taken, default=0) + 1
    if number > 999:
        raise Error(f"Roadmap numbering exhausted for {prefix}")
    key = f"{prefix}{number:03d}"
    description = getattr(arguments, "short_description", None)
    if kind == "subtask" and description is not None:
        raise Error("Short descriptions apply to milestone and feature directories")
    path = definition(project, key, description=None if kind == "subtask" else
                      arguments.title if description is None else description)
    if current_bytes(project, path) is not None:
        raise Error(f"Canonical definition already exists: {path}")
    if any(item not in indexed for item in arguments.related):
        raise Error("Related documents must already exist")
    relations = [{"type": "depends_on", "target": parent}] if parent else []
    relations += [{"type": "relates_to", "target": item} for item in sorted(set(arguments.related))]
    title, objective, criteria = arguments.title, arguments.objective, list(dict.fromkeys(arguments.criterion))
    if kind == "subtask":
        extra = {"state": "planned", "objective": objective, "criteria": criteria}
    else:
        planning = {"name": title, "objective": objective, "criteria": criteria, "documents": [path]}
        if kind == "milestone":
            planning.update(state="envisaged", audit="global", value=objective, final_value=objective,
                            risks=[], problems=[], overview=path)
        else:
            planning.update(state="planned", audit="functional", priority="important", targets=[],
                            scope=[objective], compatibility="À qualifier.")
        merged = roadmap.data | {"schema_version": 1, "vision": roadmap.data.get("vision", objective),
                                 GROUPS[kind]: getattr(roadmap, GROUPS[kind]) | {key: planning}}
        check("roadmap", merged)
        extra = {"planning": planning}
        if description is not None:
            extra["short_description"] = description
    data = lifecycle.draft(kind, key, key, title, objective[:500], relations=relations, **extra)
    body = f"# {title}\n\n{objective}\n".encode("utf-8")
    pending = {path: (None, prompt_records.serialize(data, body))}
    if kind != "subtask":
        manifest = source(project)
        before = current_bytes(project, manifest)
        config = parse_yaml(before, manifest) if before else {"schema_version": 2, "vision": objective,
                                                               "definitions": [], "versions": {}}
        config["definitions"] = sorted([*config["definitions"], key])
        check("roadmap-index", config)
        pending[manifest] = (before, yaml_text(config).encode("utf-8"))
    if arguments.apply:
        apply_changes(project, pending)
    return {"ok": True, "plan": not arguments.apply, "id": key, "path": path, "metadata": data}


def load(project, config, at=None):
    check("roadmap-index", config)
    merged = {key: value for key, value in config.items() if key != "definitions"}
    merged.update(schema_version=1, milestones={}, features={})
    directories = None
    if at:
        directories = defaultdict(list)
        root = f"{project.logical('documentation')}/roadmap"
        for path in git(project.root, "ls-tree", "-r", "-d", "--name-only", "-z", at, "--", root).split("\0"):
            if "/" in path:
                parent, name = path.rsplit("/", 1)
                directories[parent].append(name)
    for key in config["definitions"]:
        path = definition(project, key, directories=directories)
        content = changelog.snapshot_bytes(project.root, at, path) if at else current_bytes(project, path)
        if content is None:
            raise Error(f"Missing canonical roadmap definition: {path}")
        data = read_document(content)[0]
        if data.get("id") != key or "planning" not in data or data["type"] not in GROUPS:
            raise Error(f"Invalid canonical roadmap definition: {path}")
        group = GROUPS[data["type"]]
        merged[group][key] = data["planning"]
    check("roadmap", merged)
    return merged


def context(roadmap, requested, purpose):
    from .roadmap import CONTEXT_BYTES

    project = roadmap.project
    indexed, issues = lifecycle.records(project)
    if issues:
        return {"ok": False, "issues": issues}
    scopes = roadmap.milestones.keys() | roadmap.features.keys() | {
        key for key, (_, row) in indexed.items() if row["type"] == "subtask"}
    if prompt_records.SCOPE.fullmatch(requested):
        key = prompt_records.normalize_scope(requested)
        candidates = [key] if key in scopes else []
    else:
        short = re.fullmatch(r"F([0-9]{2,3})", requested)
        candidates = sorted(key for key in scopes if short and key.endswith(f"-F{int(short[1]):03d}"))
    if len(candidates) != 1:
        return {"ok": False, "issues": [{"code": "ambiguous-feature", "ids": candidates} if candidates else
                                        {"code": "unknown-scope", "id": requested}]}
    key = candidates[0]
    project_root = project.logical("documentation")
    scope = prompt_records.sequence_owner(key)
    inherited = {key, scope, scope.split("-", 1)[0]}
    search = set()
    evidence = []
    for doc_id, (_, data) in indexed.items():
        if data.get("owner") not in inherited:
            continue
        if data.get("prompt_role") == "reference":
            search.add(data["relations"][0]["target"])
        elif data["type"] in {"prompt", "prompt_fragment", "request", "progress"}:
            if not data.get("scopes") or inherited.intersection(data["scopes"]) or data["owner"] == key:
                search.add(doc_id)
        elif purpose == "resume" and data["type"] in {"tests", "audit", "validation"}:
            evidence.append(doc_id)

    def order(doc_id):
        data = indexed[doc_id][1]
        return data.get("created_on", ""), data.get("sequence", 0), doc_id

    def item(doc_id, *, content=False):
        relative, data = indexed[doc_id]
        path = f"{project_root}/{relative}"
        result = {"kind": "definition" if doc_id == key else data["type"], "id": doc_id, "path": path,
                  "title": data["title"], "owner": data["owner"], "date": data.get("created_on")}
        if content:
            with project.require(path).open("rb") as stream:
                documentation.read_front_matter(stream)
                raw = stream.read(CONTEXT_BYTES + 1)
            result["truncated"] = len(raw) > CONTEXT_BYTES
            result["text"] = getincrementaldecoder("utf-8-sig")().decode(raw[:CONTEXT_BYTES], final=not result["truncated"])
        return result

    row = indexed[key][1]
    prompts = sorted(search, key=order, reverse=True)
    evidence.sort(key=order, reverse=True)
    synthesis = {"status": "absent"}
    if purpose == "resume" and (summary_id := f"{key}:SUMMARY") in indexed:
        sources = indexed[summary_id][1]["sources"]
        actual = {}
        for doc_id in prompts:
            relative, data = indexed[doc_id]
            if data["type"] == "progress":
                continue
            path = project.require(f"{project_root}/{relative}")
            with path.open("rb") as stream:
                documentation.read_front_matter(stream)
                body = stream.read()
            payload = body.removeprefix(b"\n") if data.get("prompt_role") == "original" else GENERATED.sub(b"", body)
            actual[doc_id] = sha256(payload).hexdigest()
        synthesis = {"status": "current" if sources == actual else "stale", "document": item(summary_id),
                     "added": sorted(actual.keys() - sources.keys()), "removed": sorted(sources.keys() - actual.keys()),
                     "changed": sorted(doc_id for doc_id in actual.keys() & sources.keys() if actual[doc_id] != sources[doc_id])}
    return {"ok": True, "id": key, "purpose": purpose, "milestone": key.split("-", 1)[0],
            "state": row.get("planning", row)["state"], "objective": row.get("planning", row)["objective"],
            "criteria": row.get("planning", row)["criteria"],
            "synthesis": synthesis,
            "documents": [item(key, content=True), *(item(doc_id, content=True) for doc_id in prompts[:3])],
            "prompt_count": len(prompts), "prompt_index": [item(doc_id) for doc_id in prompts[:20]],
            "evidence": [item(doc_id) | {"result": indexed[doc_id][1].get("result"),
                                        "git_revision": indexed[doc_id][1].get("git_revision")}
                         for doc_id in evidence[:10]]}


def read_document(raw):
    with BytesIO(raw) as stream:
        header = documentation.read_front_matter(stream)
        return ({} if header is None else documentation.document_metadata(header), raw if header is None else stream.read())


def rewrite_links(body, source, destination, paths):
    def replace(match):
        if match["literal"]:
            return match[0]
        html = match["html"]
        url = (match["html_url"] or match["html_bare"]) if html else match["url"]
        wrapped = url.startswith("<")
        value = url[1:-1] if wrapped else url
        if html:
            value = unescape_html(value)
        path, suffix = re.match(r"([^?#]*)(.*)", value).groups()
        if not path or path.startswith("/") or ":" in path or "%2f" in path.lower():
            return match[0]
        path = re.sub(r"\\([() ])", r"\1", path)
        local = posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(path)))
        target = paths.get(local, local)
        if source == destination and local == target:
            return match[0]
        relative = posixpath.relpath(target, posixpath.dirname(destination) or ".")
        updated = quote(relative, safe="/.") + suffix
        if html:
            delimiter = match["quote"] or ""
            return html + delimiter + escape_html(updated) + delimiter
        return match["open"] + (f"<{updated}>" if wrapped else updated)

    text = body.decode("utf-8")
    sections = []
    start = end = 0
    marker = None
    for fence in FENCE.finditer(text):
        run, tail = fence["marker"], fence["tail"]
        if marker is not None:
            if run.startswith(marker) and not tail.strip():
                sections.append(text[start:fence.end()])
                end = fence.end()
                marker = None
        elif run[0] == "~" or "`" not in tail:
            start = fence.start()
            sections.append(MARKDOWN_LINK.sub(replace, text[end:start]))
            marker = run
    sections.append(text[start:] if marker else MARKDOWN_LINK.sub(replace, text[end:]))
    return "".join(sections).encode("utf-8")


def rewrite_unindexed_links(project, docs_root, excluded, paths):
    from . import git_standard, release_ledger

    root = project.path(docs_root)
    names = {"README.md", "AGENTS.md"}
    changelog_path = git_standard.policy(project).data["changelog"]["path"]
    if not project.path(release_ledger.source_path(project)).is_file():
        names.add(changelog_path)
    else:
        excluded = excluded | {changelog_path}
    if root.is_dir():
        issues = []
        names.update(f"{docs_root}/{relative}" for _, relative in documentation.markdown_paths(root, issues))
        if issues:
            raise Error("Could not inspect all documents before moving links", result={"issues": issues})
    for name in sorted(names - excluded):
        if (before := current_bytes(project, name)) is not None:
            after = rewrite_links(before, name, name, paths)
            if after != before:
                yield name, (before, after)


def migrate(roadmap, *, apply):
    from .roadmap import Roadmap, source

    project = roadmap.project
    counts = {group: len(getattr(roadmap, group)) for group in GROUPS.values()}
    if not roadmap.configured or roadmap.native:
        return {"ok": True, "plan": not apply, "counts": counts, "changes": [], "path_map": {}, "id_map": {}}
    docs_root = project.logical("documentation")
    map_ids = {key: prompt_records.normalize_scope(key) for key in roadmap.milestones.keys() | roadmap.features.keys()}
    if len(set(map_ids.values())) != len(map_ids):
        raise Error("Normalization would produce duplicate roadmap IDs")
    indexed, issues = lifecycle.records(project)
    if issues:
        raise Error("Resolve document errors before migrating the roadmap", result={"issues": issues})
    path_map, definitions = {}, {}
    doc_ids = dict(map_ids)
    for kind, group in GROUPS.items():
        for old, row in getattr(roadmap, group).items():
            key = map_ids[old]
            new = definition(project, key)
            item = indexed.get(old)
            previous = (f"{docs_root}/{item[0]}" if item else row.get("overview") if kind == "milestone" else None)
            if previous:
                path_map[previous] = new
                data, _ = read_document(project.require(previous).read_bytes())
                if "id" in data:
                    doc_ids[data["id"]] = key
            definitions[new] = (key, kind, row, previous)
    sequence = {}
    owned = {}
    for old_id, (relative, data) in sorted(indexed.items(), key=lambda item: (item[1][1].get("created_on", ""), item[0])):
        owner = data.get("owner")
        previous = f"{docs_root}/{relative}"
        if owner not in map_ids or previous in path_map or "prompt_role" in data:
            continue
        key = map_ids[owner]
        kind = data["type"]
        prefix = {"prompt": "P", "request": "P", "tests": "T", "audit": "A"}.get(kind)
        if prefix:
            group = (key, prefix)
            if group not in sequence:
                sequence[group] = max((record.get("sequence", 0) for _, record in indexed.values()
                                      if prefix == "P" and record.get("owner") == key), default=0)
            sequence[group] += 1
            stem = f"{key}-{prefix}{sequence[group]:03d}-{prompt_records.slug(data['title'])}"
            collection = {"P": "prompts", "T": "tests", "A": "audits"}[prefix]
        else:
            stem = f"{key}-{posixpath.basename(relative).removesuffix('.md').lower()}"
            collection = lifecycle.COLLECTIONS.get(kind)
        folder = prompt_records.folder(project, key)
        path_map[previous] = f"{folder}/{collection + '/' if collection else ''}{stem}.md"
        doc_ids[old_id] = old_id.replace(owner + ':', key + ':', 1)
        owned[previous] = key
    if len(set(map(str.casefold, path_map.values()))) != len(path_map):
        raise Error("Canonical destination filenames collide")

    def remap(value):
        if isinstance(value, str):
            return path_map.get(value, map_ids.get(value, value))
        if isinstance(value, list):
            return [remap(item) for item in value]
        if isinstance(value, dict):
            return {key: remap(item) for key, item in value.items()}
        return value

    pending = {}
    def write(path, content):
        before = current_bytes(project, path)
        if content != before:
            pending[path] = (before, content)

    def relations(data):
        return [edge | {"target": doc_ids.get(edge["target"], edge["target"])}
                if "project" not in edge else edge for edge in data.get("relations", [])]

    for dest, (key, kind, raw, previous) in definitions.items():
        if previous != dest and current_bytes(project, dest) is not None:
            raise Error(f"Roadmap destination already exists: {dest}")
        row = remap(raw)
        if kind == "milestone":
            row["overview"] = dest
        row["documents"] = list(dict.fromkeys([dest, *row.get("documents", [])]))
        data, body = read_document(project.require(previous).read_bytes()) if previous else ({}, b"")
        related = relations(data)
        dependencies = row.get("depends_on", [])
        if kind == "feature":
            dependencies = [key.rsplit("-", 1)[0], *dependencies]
        related = list({(edge["type"], edge["target"]): edge for edge in
                        [*related, *({"type": "depends_on", "target": item} for item in dependencies)]}.values())
        header = {"schema_version": 1, "id": key, "owner": key, "type": kind,
                  "title": data.get("title", row["name"]), "summary": data.get("summary", row["objective"])[:500],
                  "status": data.get("status", "draft") if data.get("type") == kind else "draft",
                  "tags": data.get("tags", []), "relations": related, "planning": row}
        for field in ("created_on", "updated_on"):
            if field in data:
                header[field] = data[field]
        for field in ("components", "category", "requirements", "legacy_source"):
            if field in data:
                header[field] = data[field]
        if previous and previous != dest:
            header["moved_from"] = provenance(project, previous)
        lifecycle.metadata(header)
        if origin := data.get("legacy_source"):
            documentation.legacy_payload_size(body, origin)
            content = f"---\n{yaml_text(header)}---\n".encode("utf-8") + body
        elif body:
            body = rewrite_links(GENERATED.sub(b"", body), previous, dest, path_map).strip(b"\r\n") + b"\n"
            content = prompt_records.serialize(header, body)
        else:
            body = f"# {row['name']}\n\n{row['objective']}\n".encode("utf-8")
            content = prompt_records.serialize(header, body)
        write(dest, content)
        if previous and previous != dest:
            write(previous, None)

    for _, (relative, data) in indexed.items():
        previous = f"{docs_root}/{relative}"
        dest = path_map.get(previous, previous)
        if dest in definitions:
            continue
        old_data, body = read_document(project.require(previous).read_bytes())
        changed_relations = relations(old_data)
        verbatim = data.get("legacy_source") or data.get("prompt_role") == "original"
        if previous != dest:
            if current_bytes(project, dest) is not None:
                raise Error(f"Roadmap destination already exists: {dest}")
            old_data.update(id=doc_ids[old_data["id"]], owner=owned[previous])
            old_data["moved_from"] = provenance(project, previous)
            if not verbatim:
                body = GENERATED.sub(b"", body)
            write(previous, None)
        revised = body if verbatim else rewrite_links(body, previous, dest, path_map)
        if previous != dest or changed_relations != data["relations"] or revised != body:
            old_data["relations"] = changed_relations
            documentation.document_metadata(yaml_text(old_data))
            write(dest, f"---\n{yaml_text(old_data)}---\n".encode("utf-8") + revised)
    inspected = {f"{docs_root}/{relative}" for relative, _ in indexed.values()} | path_map.keys()
    pending.update(rewrite_unindexed_links(project, docs_root, inspected, path_map))
    config = {key: remap(value) for key, value in roadmap.data.items() if key not in GROUPS.values()}
    config.update(schema_version=2, definitions=sorted(map_ids.values()))
    check("roadmap-index", config)
    write(source(project), yaml_text(config).encode("utf-8"))
    if apply:
        def verify():
            projected = Roadmap(project)
            records, issues = lifecycle.records(project)
            issues.extend(projected.issues())
            issues.extend(lifecycle.project_issues(projected, records))
            if issues:
                raise Error("Roadmap migration failed verification", result={"issues": issues})

        # Publish destinations before unlinking sources; use the existing checked rollback path.
        apply_changes(project, dict(sorted(pending.items(), key=lambda item: item[1][1] is None)), verify=verify)
    return {"ok": True, "plan": not apply, "counts": counts, "changes": sorted(pending),
            "path_map": path_map, "id_map": doc_ids}


def provenance(project, relative):
    return {"path": relative, "sha256": sha256(project.require(relative).read_bytes()).hexdigest()}
