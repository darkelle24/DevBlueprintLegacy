"""Lossless prompt intake using the lifecycle documents and their existing graph."""

import re
import unicodedata
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from . import doc_sections, documentation, lifecycle
from .core import Error, yaml_text


SCOPE = re.compile(r"M([0-9]{2,3})(?:-F([0-9]{2,3}))?(?:-ST([0-9]{2,3}))?")


def normalize_scope(scope):
    match = SCOPE.fullmatch(scope)
    if not match or any(int(part) == 0 for part in match.groups() if part is not None):
        raise Error(f"Invalid roadmap scope: {scope}")
    return "-".join(f"{prefix}{int(part):03d}" for prefix, part in zip(("M", "F", "ST"), match.groups()) if part)


def canonical_or_legacy_scope(scope):
    try:
        return normalize_scope(scope)
    except Error:
        return scope


def folder(project, scope, *, description=None, directories=None):
    base = f"{project.logical('documentation')}/roadmap"
    if scope == "PROJECT":
        return base
    owner, _, subtask = scope.partition("-ST")
    parts = owner.split("-")
    for index, part in enumerate(parts):
        prefix = base + "/"
        if directories is None:
            path = project.path(base)
            children = [item.name for item in path.iterdir() if item.is_dir()] if path.is_dir() else []
        else:
            children = directories.get(base, ())
        candidates = sorted(name for name in children if folder_id(name) == part)
        if len(candidates) > 1 and directories is None:
            definition = "-".join(parts[:index + 1]) + ".md"
            candidates = [name for name in candidates
                          if (path / name / definition).is_file() or (path / name / f"{part}.md").is_file()]
        if len(candidates) > 1:
            raise Error(f"Ambiguous roadmap directory for {part}: {', '.join(candidates)}")
        name = candidates[0] if candidates else part
        if not candidates and index == len(parts) - 1 and description is not None:
            name = described_folder(part, description)
        base = prefix + name
    return f"{base}/subtasks/ST{subtask}" if subtask else base


def folder_id(name):
    match = re.fullmatch(r"([MF][0-9]{2,3})(?:[- ].*)?", name, re.I)
    return match[1].upper() if match else None


def described_folder(key, description):
    words = slug(description, limit=None, fallback="").split("-")
    parts = []
    length = 0
    for word in words[:10]:
        if not word or length + len(word) + bool(parts) > 60:
            break
        parts.append(word)
        length += len(word) + (len(parts) > 1)
    if not parts:
        raise Error(f"Missing short description for {key}")
    return key + "-" + "-".join(parts)


def slug(title, *, limit=60, fallback="prompt"):
    value = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-")[:limit].rstrip("-") or fallback


def register(operations, action):
    command = action(operations, "record-prompt", "record an original prompt and scoped references without splitting")
    command.add_argument("--input", type=Path, required=True, help="UTF-8 Markdown with confidential data already removed")
    command.add_argument("--title", required=True)
    command.add_argument("--scope", action="append", default=[])
    command.add_argument("--related", action="append", default=[], help="existing document ID")
    command.add_argument("--operation-id", default="", help="distinguish otherwise identical demands and retry safely")
    command.add_argument("--origin", choices=("user", "delegation"), default="user")
    command.add_argument("--apply", action="store_true")


def scopes_for(roadmap, indexed, requested):
    declared = {normalize_scope(scope) for scope in roadmap.milestones.keys() | roadmap.features.keys()}
    declared |= {data["owner"] for _, data in indexed.values() if data["type"] == "subtask"}
    scopes = sorted({normalize_scope(scope) for scope in requested})
    if any(scope not in declared for scope in scopes):
        raise Error("Unknown roadmap scope; omit --scope to preserve the request at project level pending assignment")
    if len(scopes) < 2:
        return (scopes[0] if scopes else "PROJECT"), scopes, []
    if any("-ST" in scope for scope in scopes):
        raise Error("A subtask prompt requires one explicit subtask scope")
    milestones = {scope.split("-", 1)[0] for scope in scopes}
    owner = next(iter(milestones)) if len(milestones) == 1 else "PROJECT"
    return owner, scopes, [scope for scope in scopes if scope != owner]


def sequence_owner(owner):
    return owner.split("-ST", 1)[0]


def numbered_name(owner, prefix, number, title):
    scope, _, subtask = owner.partition("-ST")
    suffix = f"-ST{subtask}" if subtask else ""
    return f"{scope}-{prefix}{number:03d}{suffix}-{slug(title)}.md"


def serialize(data, body):
    return f"---\n{yaml_text(data)}---\n\n".encode("utf-8") + body


def execute(arguments, roadmap, indexed):
    from .doc_network import Change, apply

    project = roadmap.project
    owner, scopes, targets = scopes_for(roadmap, indexed, arguments.scope)
    if arguments.origin == "delegation" and ("-ST" not in owner or not arguments.related):
        raise Error("A delegation requires one explicit subtask and related source documents")
    try:
        with arguments.input.open("rb") as stream:
            body = stream.read(1024 * 1024 + 1)
        body.decode("utf-8")
    except (OSError, UnicodeError) as exc:
        raise Error("Prompt input must be a readable UTF-8 file") from exc
    if not body.strip() or len(body) > 1024 * 1024 or b"\x00" in body:
        raise Error("Prompt input must be nonempty UTF-8 text of at most 1 MiB")
    if any(key not in indexed for key in arguments.related):
        raise Error("Related documents must already exist")
    if len(arguments.operation_id) > 120 or not re.fullmatch(r"[a-zA-Z0-9._-]*", arguments.operation_id):
        raise Error("Invalid operation ID")
    digest = sha256(body).hexdigest()
    identity = yaml_text([owner, scopes, arguments.operation_id, arguments.origin, digest])
    token = sha256(identity.encode()).hexdigest().upper()
    original_id = f"PRM-{token}"
    writes = []
    numbered = []
    for path, row in indexed.values():
        if row["type"] not in {"prompt", "request"}:
            continue
        group = sequence_owner(row["owner"])
        match = re.match(rf"{group}-P([0-9]{{3}})-", path.rsplit("/", 1)[-1])
        numbered.append((group, row.get("sequence", int(match[1]) if match else 0)))

    def allocate(scope, key, title, role, relations, **extra):
        common = dict(prompt_role=role, relations=relations, **extra)
        if key in indexed:
            relative, data = indexed[key]
            if any(data.get(field) != value for field, value in (common | {"owner": scope, "title": title}).items()):
                raise Error(f"Existing prompt record differs from this request: {key}")
            return f"{project.logical('documentation')}/{relative}", data, False
        group = sequence_owner(scope)
        number = max((value for namespace, value in numbered if namespace == group), default=0) + 1
        if number > 999:
            raise Error(f"Prompt sequence exhausted for {group}")
        numbered.append((group, number))
        name = numbered_name(scope, "P", number, title)
        relative = f"{folder(project, scope)}/prompts/{name}"
        data = lifecycle.draft("prompt", scope, key, title, sequence=number, **common)
        return relative, data, True

    related = [{"type": "relates_to", "target": key} for key in sorted(set(arguments.related))]
    path, original, new = allocate(owner, original_id, arguments.title, "original", related,
                                   source_sha256=digest, origin=arguments.origin, scopes=scopes)
    if new:
        writes.append(Change(path, None, serialize(original, body)))
    else:
        with BytesIO(project.require(path).read_bytes()) as stream:
            documentation.read_front_matter(stream)
            if stream.read() != b"\n" + body:
                raise Error("The original prompt bytes differ from the recorded request")
    references = []
    for scope in targets:
        ref_id = "PRM-" + sha256(f"{token}:{scope}".encode()).hexdigest().upper()
        relations = [{"type": "relates_to", "target": original_id}]
        ref, data, new = allocate(scope, ref_id, "Reference", "reference", relations)
        if new:
            label = doc_sections.link(ref, path)
            text = "## Relations documentaires\n\n| Relation | Document |\n| --- | --- |\n" + f"| Associé à | {label} |"
            rendered, _ = doc_sections.render("# Référence au prompt original\n", {"relations": text})
            writes.append(Change(ref, None, serialize(data, rendered.encode())))
        references.append({"path": ref, "metadata": data})
    if arguments.apply:
        apply(project, writes)
        for change in writes:
            if project.require(change.relative).read_bytes() != change.after:
                raise Error(f"Prompt record could not be verified: {change.relative}")
    return {"ok": True, "plan": not arguments.apply, "assignment_pending": not scopes,
            "original": {"path": path, "metadata": original}, "references": references}
