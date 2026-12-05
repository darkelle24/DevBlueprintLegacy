"""Plan portable document renames and hand their paths to reference repair."""

import re
import tempfile
import unicodedata
from contextlib import nullcontext
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from . import doc_network, document_links, documentation, prompt_records, reference_paths
from .core import Error, git, portable


DOCUMENT_PREFIXES = "|".join(prefix for prefix, _ in documentation.TYPES.values())
NUMBER = r"[0-9]{3}"
FILE_ID = re.compile(
    rf"(?P<identity>(?:{DOCUMENT_PREFIXES})-[0-9]{{3,}}|"
    rf"M{NUMBER}(?:-F{NUMBER})?(?:-(?:P|A|T){NUMBER})?(?:-ST{NUMBER})?|"
    rf"PROJECT-(?:P|A|T){NUMBER}|(?:F|ST|P|A|T){NUMBER})(?=-|$)", re.I)
TYPED_FILENAME = re.compile(r"[A-Za-z]+-[0-9]{3,}(?:-|$)")


@dataclass(frozen=True)
class Move:
    old: str
    new: str
    directory: bool = False


def portable_key(path):
    return unicodedata.normalize("NFC", path).casefold()


def scope(project, changed=False, commit=None):
    if commit:
        head = reference_paths.head_at(project)
        sha, _, rows = reference_paths.selected(project, commit, 1, head)
        later = {row.old: row.new for row in reference_paths.changed(project, sha) if row.old}
        return {later.get(row.new, row.new) for row in rows if row.new} - {None}
    if changed:
        head = reference_paths.head_at(project)
        return {row.new for row in reference_paths.changed(project, head) if row.new}
    return None


def inventory(project):
    return document_links.discover(project)


def roadmap_folder_name(name, ids, data):
    owner = "-".join(ids)
    if not data or data["id"] != owner or data["type"] != ("milestone" if len(ids) == 1 else "feature"):
        raise Error(f"Definition identity differs from {owner}")
    suffix = name[len(ids[-1]):].lstrip("- ")
    title = re.sub(r"^M[0-9]{2,3}\s*[-–—:]\s*", "", data["title"], flags=re.I)
    return prompt_records.described_folder(ids[-1], suffix or data.get("short_description") or title)


def filename_with_canonical_id(path, match):
    return match["identity"].upper() + path.name[match.end():]


def is_normalization(project, old, new, metadata):
    """Check changed path components against the naming rules at the source revision."""
    source, target = PurePosixPath(old), PurePosixPath(new)
    docs = PurePosixPath(project.logical("documentation"))
    if old == new or not source.is_relative_to(docs) or not target.is_relative_to(docs):
        return False
    original, updated = source.relative_to(docs).parts, target.relative_to(docs).parts
    if len(original) != len(updated):
        return False
    for index, (first, second) in enumerate(zip(original, updated)):
        if first == second:
            continue
        if index in (1, 2) and original[0] == "roadmap":
            ids = [prompt_records.folder_id(part) for part in original[1:index + 1]]
            if all(key and key.startswith(prefix) and len(key) == 4 for key, prefix in zip(ids, "MF")):
                definition = docs.joinpath(*original[:index + 1], "-".join(ids) + ".md")
                if (data := metadata(str(definition))) and second == roadmap_folder_name(first, ids, data):
                    continue
        if (index != len(original) - 1 or source.suffix.casefold() not in document_links.MARKDOWN
                or not (match := FILE_ID.match(source.stem)) or second != filename_with_canonical_id(source, match)):
            return False
    return True


def plan(project, names, selected=None):
    docs = project.logical("documentation")
    root = PurePosixPath(docs, "roadmap")
    folder_names = set()
    file_names = set()
    for name in names if selected is None else names & selected:
        path = PurePosixPath(name)
        if path.is_relative_to(docs) and path.suffix.casefold() in document_links.MARKDOWN:
            file_names.add(path)
        if path.is_relative_to(root):
            folder_names.update(root.joinpath(*path.relative_to(root).parts[:depth])
                                for depth in (1, 2) if len(path.relative_to(root).parts) > depth)
    moves, issues = [], []
    for folder in sorted(folder_names):
        parts = folder.relative_to(root).parts
        ids = [prompt_records.folder_id(part) for part in parts]
        if not all(key and key.startswith(prefix) and len(key) == 4 for key, prefix in zip(ids, "MF")):
            continue
        owner = "-".join(ids)
        definition = folder / (owner + ".md")
        if not project.path(str(definition)).is_file():
            continue
        try:
            data = documentation.markdown_metadata(project.path(str(definition)))
            target = roadmap_folder_name(folder.name, ids, data)
            if folder.name != target:
                moves.append(Move(str(folder), str(folder.with_name(target)), True))
        except (Error, OSError, UnicodeError) as exc:
            issues.append({"path": str(definition), "code": "invalid-roadmap-name", "message": str(exc)})
    for path in sorted(file_names):
        match = FILE_ID.match(path.stem)
        if match is None:
            if TYPED_FILENAME.match(path.stem):
                try:
                    data = documentation.markdown_metadata(project.path(str(path)))
                except (Error, OSError, UnicodeError):
                    data = None
                if data and data["type"] in documentation.TYPES:
                    issues.append({"path": str(path), "code": "unknown-document-prefix",
                                   "message": f"Expected a filename compatible with {data['id']}"})
            continue
        identity = match["identity"].upper()
        target = path.with_name(filename_with_canonical_id(path, match))
        try:
            data = documentation.markdown_metadata(project.path(str(path)))
            if data and (data["type"] in documentation.TYPES and data["id"] != identity
                         or data["type"] in {"milestone", "feature", "subtask"} and data["id"] != identity):
                raise Error(f"Filename identity differs from {data['id']}")
            if data and "sequence" in data:
                number = {"prompt": "P", "audit": "A", "tests": "T"}.get(data["type"])
                owner, _, subtask = data["owner"].partition("-ST")
                if number and identity != f"{owner}-{number}{data['sequence']:03d}" + (f"-ST{subtask}" if subtask else ""):
                    raise Error(f"Filename identity differs from {data['owner']} sequence {data['sequence']}")
            if target != path:
                moves.append(Move(str(path), str(target)))
        except (Error, OSError, UnicodeError) as exc:
            issues.append({"path": str(path), "code": "invalid-document-name", "message": str(exc)})
    destinations = set()
    entries = {}
    for move in moves:
        target = portable(move.new)
        parent, name = target.rsplit("/", 1)
        if parent not in entries:
            entries[parent] = [child.name for child in project.path(parent).iterdir()]
        key = portable_key(target)
        existing = any(portable_key(child) == portable_key(name) and f"{parent}/{child}" != move.old
                       for child in entries[parent])
        if existing or key in destinations:
            issues.append({"path": move.old, "destination": target, "code": "name-collision"})
        destinations.add(key)
    return moves, issues


def relocate(name, moves):
    for move in reversed(moves):
        if name == move.old:
            name = move.new
        elif move.directory and name.startswith(move.old + "/"):
            name = move.new + name[len(move.old):]
    return name


def move_file(source, destination):
    # Move through a sibling so Windows performs both halves of a case-only rename.
    directory = Path(tempfile.mkdtemp(prefix=".blueprint-rename-", dir=source.parent))
    temporary = directory / "entry"
    try:
        source.rename(temporary)
        try:
            if any(portable_key(path.name) == portable_key(destination.name) for path in destination.parent.iterdir()):
                raise Error(f"Destination already exists: {destination.name}")
            temporary.rename(destination)
        except (Error, OSError):
            try:
                if source.exists() or source.is_symlink():
                    raise OSError("The original path was recreated")
                temporary.rename(source)
            except OSError as exc:
                raise Error(f"Rename recovery requires review. Original contents are preserved at {temporary}") from exc
            raise
    finally:
        if not temporary.exists():
            directory.rmdir()


def repair(project, names, moves, *, apply, synchronize=True, rows=(), baseline=None, all_files=False, historic=False,
           subsequent=(), selected_commit=None):
    sources = names | {move.old for move in moves if move.directory}
    locations = {new: old for old in sources if (new := relocate(old, moves)) != old}
    renames = [reference_paths.Operation("R", old, new) for new, old in sorted(locations.items())]
    mapping = {row.old: row.new for row in rows if row.old and row.kind in {"D", "R"}}
    # The Git rows describe changes before the naming plan. Compose only their destinations.
    combined = [reference_paths.Operation(row.kind, row.old, relocate(row.new, moves) if row.new else None, row.blob)
                for row in rows]
    combined.extend(row for row in renames if row.old not in mapping)
    later = [reference_paths.Operation(row.kind, row.old, relocate(row.new, moves) if row.new else None, row.blob)
             for row in subsequent]
    final_names = {relocate(name, moves) for name in names}
    changes, issues, count, scanned = document_links.plan(
        project, combined, final_names, baseline=baseline, all_files=all_files, relocated=locations,
        subsequent=later, selected=selected_commit,
        selected_paths={row.old: row.new for row in rows if row.old and row.new} if selected_commit else None,
        history=document_links.History(project) if baseline and (historic or any(
            row.kind == "D" and row.new is None for row in combined)) else None)
    blockers = [item for item in issues if item["code"] != "protected-document"]
    generated = []
    if apply and not blockers:
        completed = []
        applied = False
        try:
            for index, move in enumerate(moves):
                source = relocate(move.old, moves[:index])
                destination = relocate(move.new, moves[:index])
                move_file(project.path(source), project.path(destination))
                completed.append((source, destination))
            doc_network.apply(project, changes)
            applied = True
            if synchronize:
                from . import changelog_migration, git_standard
                from .distribution import apply_changes

                def sync():
                    report = doc_network.maintain(doc_network.Network(project), "sync", changed=not all_files)
                    if not report["ok"]:
                        raise Error("Generated documentation could not be synchronized", result=report)
                    generated.extend(report["files"])

                moved = {row.old: row.new for row in later if row.kind in {"R", "D"}}
                redirects = {row.old: moved.get(row.new, row.new) for row in combined if row.kind == "R"}
                pending = changelog_migration.relocated_views(project, git_standard.policy(project),
                                                              {old: new for old, new in redirects.items() if new})
                apply_changes(project, pending, verify=sync)
                generated.extend(pending)
        except (Error, OSError):
            if applied:
                doc_network.apply(project, [doc_network.Change(item.relative, item.after, item.before)
                                            for item in reversed(changes)])
            for source, destination in reversed(completed):
                move_file(project.path(destination), project.path(source))
            raise
    paths = locations.keys() | locations.values() | {item.relative for item in changes} | set(generated)
    return {"ok": not blockers, "plan": not apply, "files_renamed": sum(not move.directory for move in moves),
            "directories_renamed": sum(move.directory for move in moves), "links_repaired": count if apply and not blockers else 0,
            "links_planned": count, "documents_updated": len(generated), "files_scanned": scanned,
            "files": sorted(paths), "unresolved": len(blockers), "issues": issues}


def register(group, action):
    names = action(group, "naming", "check and normalize document names").add_subparsers(dest="naming", required=True)
    for name in ("check", "repair"):
        command = action(names, name, f"{name} document and roadmap names")
        modes = command.add_mutually_exclusive_group(required=name == "repair")
        modes.add_argument("--all", action="store_true")
        modes.add_argument("--changed", action="store_true")
        modes.add_argument("--commit")
        if name == "repair":
            effect = command.add_mutually_exclusive_group()
            effect.add_argument("--apply", action="store_true")
            effect.add_argument("--dry-run", action="store_true")


def execute(arguments, project):
    if git(project.root, "rev-parse", "--show-prefix"):
        raise Error("The project must be at the selected Git repository root")
    apply = getattr(arguments, "apply", False)
    with project.project_lock() if apply else nullcontext():
        names = inventory(project)
        moves, issues = plan(project, names, scope(project, arguments.changed, arguments.commit))
        operations = [{"type": "move", "from": move.old, "to": relocate(move.old, moves)} for move in moves]
        if issues or arguments.naming == "check":
            return {"ok": not issues and not moves, "operations": operations, "issues": issues}
        return {"operations": operations, **repair(project, names, moves, apply=apply, synchronize=bool(moves))}
