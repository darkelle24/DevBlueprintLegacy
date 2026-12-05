"""Normalize Git and explicit file changes without updating the real index."""

from dataclasses import dataclass
from hashlib import new as digest
from pathlib import PurePosixPath

from .core import Error, git, portable


def private(name):
    parts = {part.casefold() for part in PurePosixPath(name).parts}
    return any(part == ".env" or part.startswith(".env.") or part in {"credentials.json", ".netrc", "secrets"}
               or part.endswith((".pem", ".key", ".pfx")) for part in parts)


@dataclass(frozen=True)
class Operation:
    kind: str
    old: str | None
    new: str | None
    blob: str | None = None


def entries(project, *options, index=None):
    return {path for path in git(project.root, "-c", "core.ignorecase=false", "ls-files", "-z", *options,
                                 index=index).split("\0") if path}


def diff(project, *revisions, exact=False, index=None):
    rename = "--find-renames=100%" if exact else "--find-renames"
    tokens = iter(git(project.root, "diff", "--raw", "-z", "--no-abbrev", rename,
                      "--no-ext-diff", *revisions, "--", index=index).split("\0"))
    for header in tokens:
        if not header:
            break
        old_mode, new_mode, old_blob, _, status = header.split()
        path = next(tokens)
        other = next(tokens) if status.startswith(("R", "C")) else path
        if status[0] in "AMDR" and all(mode in {"000000", "100644", "100755"}
                                       for mode in (old_mode[1:], new_mode)):
            yield Operation(status[0], path if status[0] != "A" else None,
                            other if status[0] != "D" else None, old_blob)


def current_path(project, name):
    try:
        return project.path(name)
    except Error:
        return None


def changed(project, head, *, staged=False, index=None):
    pending = entries(project, "--others", "--exclude-standard") if not staged else set()
    if head is None and not staged:
        return [Operation("A", None, path) for path in sorted(entries(project, "--cached") | pending)]
    options = ("--cached",) if staged else ()
    rows = list(diff(project, *options, *((head,) if head else ()), index=index))
    deleted = {}
    for row in rows:
        if row.kind == "D":
            deleted.setdefault(row.blob, []).append(row.old)
    matches = {}
    remaining = set(pending)
    if deleted and pending:
        algorithm = git(project.root, "rev-parse", "--show-object-format")
        for name in sorted(pending):
            if private(name):
                continue
            path = current_path(project, name)
            if path is None or not path.is_file() or path.stat().st_size > 8 * 1024 * 1024:
                continue
            raw = path.read_bytes()
            for blob in {digest(algorithm, b"blob %d\0" % len(data) + data).hexdigest()
                         for data in {raw, raw.replace(b"\r\n", b"\n")}} & deleted.keys():
                matches.setdefault(blob, []).append(name)
    unique = {blob: paths[0] for blob, paths in matches.items() if len(paths) == len(deleted[blob]) == 1}
    for blob, name in list(unique.items()):
        if sum(name in paths for paths in matches.values()) > 1:
            del unique[blob]
    result = []
    for row in rows:
        if row.kind == "D" and row.blob in unique:
            name = unique[row.blob]
            result.append(Operation("R", row.old, name, row.blob))
            remaining.discard(name)
        else:
            result.append(row)
    return result + [Operation("A", None, path) for path in sorted(remaining)]


def head_at(project):
    try:
        return git(project.root, "rev-parse", "--verify", "HEAD")
    except Error:
        git(project.root, "rev-parse", "--git-dir")
        return None


def selected(project, value, parent_number, head):
    sha = git(project.root, "rev-parse", "--verify", "--end-of-options", value + "^{commit}")
    if not head:
        raise Error("The selected commit must be reachable from HEAD")
    if sha != head:
        try:
            git(project.root, "merge-base", "--is-ancestor", sha, head)
        except Error:
            raise Error("The selected commit must be reachable from HEAD") from None
    header = git(project.root, "cat-file", "commit", sha).partition("\n\n")[0]
    parents = [line[7:] for line in header.splitlines() if line.startswith("parent ")]
    if not parents and parent_number == 1:
        rows = [Operation("A", None, name) for name in
                git(project.root, "ls-tree", "-r", "--name-only", "-z", sha).split("\0") if name]
        return sha, None, rows
    if not 1 <= parent_number <= len(parents):
        raise Error("The selected commit has no such parent")
    parent = parents[parent_number - 1]
    try:
        git(project.root, "cat-file", "-e", parent + "^{commit}")
    except Error:
        raise Error("The selected parent is unavailable locally (possibly a shallow clone)") from None
    return sha, parent, list(diff(project, parent, sha))


def removals(project, name, revision="HEAD"):
    return git(project.root, "log", "--no-patch", "--first-parent", "--diff-merges=first-parent", "--no-renames",
               "--diff-filter=D", "-2", "--format=%H", revision, "--", ":(literal)" + portable(name)).splitlines()


def explicit(project, specifications, names):
    operations = {}
    for specification in specifications:
        if not isinstance(specification, dict):
            raise Error("Invalid explicit reference operation")
        kind = specification.get("type")
        if kind == "move":
            old = portable(specification.get("from"))
            new = portable(specification.get("to"))
        elif kind == "delete":
            old = portable(specification.get("path"))
            new = portable(specification["replacement"]) if "replacement" in specification else None
        else:
            raise Error("Expected a move or delete operation")
        if old in operations or old == new:
            raise Error(f"Conflicting operations for {old}")
        operations[old] = (kind, new)
    rows = []
    destinations = {}
    chains = {}
    for old, (kind, new) in operations.items():
        seen = {old}
        while new in operations:
            if new in seen:
                raise Error(f"Cyclic reference operation for {old}")
            seen.add(new)
            new = operations[new][1]
        chains[old] = seen
        if new is None:
            rows.append(Operation("D", old, None))
            continue
        target = project.path(new)
        if target.is_dir() and kind == "move":
            mapped = [(old + "/" + name[len(new) + 1:], name) for name in names
                      if PurePosixPath(name).is_relative_to(new) and name != new]
            if not mapped:
                raise Error(f"No project files found in {new}")
        elif target.is_file():
            mapped = [(old, new)]
        else:
            raise Error(f"Destination does not exist: {new}")
        for source, destination in mapped:
            earlier_source, earlier_root = destinations.setdefault(destination, (source, old))
            if earlier_source != source and earlier_root not in seen and old not in chains[earlier_root]:
                raise Error(f"Multiple operations target {destination}")
            rows.append(Operation("R" if kind == "move" else "D", source, destination))
    return rows
