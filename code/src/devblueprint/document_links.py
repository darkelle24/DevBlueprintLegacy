"""Plan and repair project references conservatively in the current worktree."""

import json
import posixpath
import re
from contextlib import nullcontext
from dataclasses import dataclass
from difflib import SequenceMatcher
from functools import lru_cache
from html import escape, unescape
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote

from . import changelog, doc_network, documentation, git_standard, reference_formats, reference_paths
from .core import Error, TEMPLATE_DIRECTORY, git, portable
from .roadmap_structure import FENCE, MARKDOWN_LINK

MARKDOWN = {".md", ".markdown"}
MARKDOWN_OR_WIKI = re.compile(MARKDOWN_LINK.pattern + r"|(?<![\\\[])\[\[(?P<wiki>[^|\]\r\n]+)(?:\|[^\]\r\n]*)?\]\]",
                              MARKDOWN_LINK.flags)
EXCLUDED = {".git", ".local", ".venv", "venv", "node_modules", "vendor", "__pycache__",
            ".cache", "artifacts", "dist", "build"}


@dataclass(frozen=True)
class Reference:
    start: int
    end: int
    value: str
    html: bool
    wiki: bool = False


def markdown_sections(text):
    start = end = 0
    fence = None

    for match in FENCE.finditer(text):
        marker, tail = match["marker"], match["tail"]
        if fence is not None:
            if marker.startswith(fence) and not tail.strip():
                end = match.end()
                fence = None
        elif marker[0] == "~" or "`" not in tail:
            start = match.start()
            yield end, start
            fence = marker
    if fence is None:
        yield end, len(text)


def markdown_references(text):
    for begin, end in markdown_sections(text):
        for match in MARKDOWN_OR_WIKI.finditer(text[begin:end]):
            if match["literal"]:
                continue
            key = next(key for key in ("html_url", "html_bare", "url", "wiki") if match[key] is not None)
            first, last = match.span(key)
            value = match[key]
            if key == "url" and value.startswith("<"):
                value, first, last = value[1:-1], first + 1, last - 1
            html = key.startswith("html_")
            yield Reference(begin + first, begin + last, unescape(value) if html else value, html, key == "wiki")


def local_reference(value, source):
    path, suffix = re.fullmatch(r"([^?#]*)(.*)", value).groups()
    if path.startswith("/") or ":" in path or re.search(r"%2f|%5c", path, re.I):
        return None
    path = unquote(re.sub(r"\\([() ])", r"\1", path))
    target = posixpath.normpath(posixpath.join(posixpath.dirname(source), path)) if path else source
    try:
        if target != ".":
            portable(target)
    except Error:
        return None
    return target, suffix


def relative_reference(source, target, suffix):
    relative = "" if source == target and suffix.startswith("#") else posixpath.relpath(
        target, posixpath.dirname(source) or ".")
    return quote(relative, safe="-._~/") + suffix


def relocate_markdown(text, source, destination, resolve):
    edits = []
    for ref in markdown_references(text):
        if ref.wiki:
            continue  # Wiki links without an explicit relative prefix are vault-relative.
        if current := local_reference(ref.value, source):
            target, suffix = current
            updated = resolve(target, suffix)
            if updated is not None and (updated != current or source != destination):
                href = relative_reference(destination, *updated)
                edits.append((ref.start, ref.end, escape(href, quote=True) if ref.html else href))
    for start, end, value in reversed(edits):
        text = text[:start] + value + text[end:]
    return text


def protected(name, text, generated):
    if name in generated or {"archive", "archives"}.intersection(PurePosixPath(name).parts[:-1]):
        return True
    if not text.startswith("---"):
        return False
    try:
        metadata = documentation.parse_markdown_metadata(text) or {}
    except Error:
        return True  # Never rewrite unknown or invalid documentary front matter.
    return (metadata.get("status") == "archived" or metadata.get("prompt_role") == "original"
            or metadata.get("type") in {"audit", "publication", "migration_report"}
            or metadata.get("type") == "review" and metadata.get("status") != "draft"
            or any(key in metadata for key in ("source_sha256", "legacy_source", "git_revision")))


def discover(project, *, staged=False, index=None):
    if staged:
        names = {path for entry in reference_paths.entries(project, "--stage", index=index)
                 for mode, _, stage, path in [entry.replace("\t", " ", 1).split(" ", 3)]
                 if mode in {"100644", "100755"} and stage == "0"}
    else:
        names = reference_paths.entries(project, "--cached")
    if not staged:
        names |= reference_paths.entries(project, "--others", "--exclude-standard")
    excluded = EXCLUDED | {project.logical("artifacts").split("/", 1)[0].casefold()}
    eligible = {name for name in names if not reference_paths.private(name)
                and not excluded.intersection(part.casefold() for part in PurePosixPath(name).parts)}
    if staged:
        return eligible
    directory_entries = {}
    existing = set()
    for name in sorted(eligible):
        path = reference_paths.current_path(project, name)
        if path is None or not path.is_file():
            continue
        if path.parent not in directory_entries:
            directory_entries[path.parent] = {child.name for child in path.parent.iterdir()}
        if path.name in directory_entries[path.parent]:
            existing.add(name)
    return existing


def load_text(data):
    if b"\0" in data:
        return None
    try:
        return data.decode("utf-8-sig")
    except UnicodeError:
        return None


def heading_renames(before, after):
    heading = re.compile(r"^ {0,3}(#{1,6})[ \t]+([^\r\n]+?)[ \t]*#*[ \t]*$", re.M)

    def headings(text):
        return [changelog.markdown_slug(match[2]) for start, end in markdown_sections(text)
                for match in heading.finditer(text[start:end].replace("\r\n", "\n"))]

    old, new = before.splitlines(), after.splitlines()
    old_headings, new_headings = headings(before), headings(after)
    old_anchors, new_anchors = changelog.markdown_anchors(before), changelog.markdown_anchors(after)
    for tag, a, b, c, d in SequenceMatcher(None, old, new).get_opcodes():
        if tag != "replace" or b - a != 1 or d - c != 1 or not (a or b < len(old)):
            continue
        first, second = heading.fullmatch(old[a]), heading.fullmatch(new[c])
        if not first or not second or first[1] != second[1]:
            continue
        old_slug, new_slug = (changelog.markdown_slug(match[2]) for match in (first, second))
        if (old_headings.count(old_slug) == new_headings.count(new_slug) == 1
                and old_slug in old_anchors - new_anchors and new_slug in new_anchors - old_anchors):
            yield old_slug, new_slug


class History:
    def __init__(self, project):
        self.project = project
        self.removals = lru_cache(maxsize=None)(lambda name: reference_paths.removals(project, name))
        self.edge = lru_cache(maxsize=None)(self.edge)
        self.trace = lru_cache(maxsize=None)(self.trace)

    def edge(self, sha):
        parent = git(self.project.root, "rev-parse", "--verify", sha + "^1")
        return parent, {row.old: row for row in reference_paths.diff(self.project, parent, sha, exact=True) if row.old}

    def trace(self, path):
        if not reference_paths.head_at(self.project):
            return None
        seen = set()
        previous = None
        for _ in range(32):
            if path in seen:
                break
            seen.add(path)
            removals = self.removals(path)
            if len(removals) > 1:
                break
            if not removals:
                if previous and not git(self.project.root, "log", "--no-patch", "--first-parent", "--diff-merges=first-parent",
                                        "--no-renames", "--diff-filter=A", "-1", "--format=%H",
                                        previous + "..HEAD", "--", ":(literal)" + path):
                    return path, None
                break
            sha = removals[0]
            if previous:
                if sha == previous:
                    break
                try:
                    git(self.project.root, "merge-base", "--is-ancestor", previous, sha)
                except Error:
                    break
            parent, rows = self.edge(sha)
            row = rows.get(path)
            if row and row.kind == "D":
                return path, parent
            if row is None or row.kind != "R":
                break
            previous, path = sha, row.new
        return None

    def historical_url(self, revision, path, suffix):
        link = changelog.commit_link(self.project.root, revision)
        if not link or PurePosixPath(path).suffix.casefold() not in MARKDOWN:
            return None
        text = changelog.snapshot(self.project.root, revision, path)
        fragment = suffix.partition("#")[2]
        if text is None or (fragment and unquote(fragment) not in changelog.markdown_anchors(text)):
            return None
        base = link.rsplit("/commit/", 1)[0]
        route = "blob" if base.startswith("https://github.com/") else "src/commit"
        return f"{base}/{route}/{revision}/{quote(path, safe='-._~/')}{suffix}"


def plan(project, rows, names, *, baseline=None, subsequent=(), all_files=False, staged=False, check=False,
         history=None, index=None, selected=None, relocated=None, selected_paths=None):
    relocated = relocated or {}
    old_locations = set(relocated.values())
    later = {row.old: row.new for row in subsequent if row.old and row.kind in {"D", "R"}}
    mappings = {row.old: later.get(row.new, row.new) for row in rows if row.old}
    old_spellings = {old for old, new in mappings.items() if new and new != old and new.casefold() == old.casefold()}
    if selected_paths is None:
        selected_paths = {row.old: row.new for row in rows if row.old and row.new}
    affected = {target for target in mappings.values() if target} | {row.new for row in rows if row.new}
    origins = {}
    moved = {row.old for row in rows if row.kind == "R"}
    for old, new in mappings.items():
        if new and old != new and old in moved:
            origins.setdefault(new, set()).add(old)
    for row in subsequent:
        if row.kind == "R" and row.new not in origins:
            origins.setdefault(row.new, set()).add(row.old)
    generated = set()
    from . import release_ledger

    ledger_path = release_ledger.source_path(project)
    if project.path(ledger_path).is_file():
        generated.add(git_standard.policy(project).data["changelog"]["path"])
    generated.update(name for name in names if re.fullmatch(r"changelog/CHANGELOG-V[0-9]+\.md", name))
    folders = {".", *(str(folder) for name in names for folder in PurePosixPath(name).parents)}
    spelling = {name.casefold() for name in names | folders}

    @lru_cache(maxsize=None)
    def target_text(name):
        if not staged:
            path = reference_paths.current_path(project, relocated.get(name, name))
            if path is not None and path.is_file():
                return load_text(path.read_bytes()) or ""
        elif name in names:
            return git(project.root, "show", ":" + name, index=index)
        return ""

    @lru_cache(maxsize=None)
    def anchors(name):
        return changelog.markdown_anchors(target_text(name))

    @lru_cache(maxsize=None)
    def previous_text(name):
        return changelog.snapshot(project.root, baseline, name) if baseline else None

    @lru_cache(maxsize=None)
    def anchor_map(old, new):
        original = previous_text(old)
        return dict(heading_renames(original, target_text(new))) if original else {}

    @lru_cache(maxsize=None)
    def verified_destination(old, new):
        expected = selected_paths.get(old)
        if not selected or expected is None:
            return True
        path = reference_paths.current_path(project, relocated.get(new, new))
        if path is None or not path.is_file() or reference_paths.private(new):
            return False
        previous = changelog.snapshot_bytes(project.root, selected, expected)
        current = path.read_bytes()
        if previous is None:
            return False
        if previous == current:
            return True
        if PurePosixPath(new).suffix.casefold() not in MARKDOWN:
            return False
        first, second = load_text(previous), load_text(current)
        if not first or not second:
            return False
        if first.replace("\r\n", "\n") == second.replace("\r\n", "\n"):
            return True
        try:
            original = documentation.parse_markdown_metadata(first)
            found = documentation.parse_markdown_metadata(second)
        except Error:
            return False
        return bool(original and found and original["id"] == found["id"] and original["type"] == found["type"])

    @lru_cache(maxsize=None)
    def exists(name):
        if staged:
            return (name in names or name in folders
                    or (name.startswith(TEMPLATE_DIRECTORY + "/") and name + ".jinja" in names))
        if name == ".":
            return True
        if name in old_locations and name not in relocated:
            return False
        if name.casefold() in spelling and name not in names and name not in folders:
            return False
        path = reference_paths.current_path(project, relocated.get(name, name))
        if path is not None and name in old_spellings and path.parent.is_dir():
            return any(entry.name == path.name and (entry.is_file() or entry.is_dir())
                       for entry in path.parent.iterdir())
        if path is not None and (path.is_file() or path.is_dir()):
            return True
        if name.startswith(TEMPLATE_DIRECTORY + "/"):
            template = reference_paths.current_path(project, name + ".jinja")
            return template is not None and template.is_file()
        return False

    def valid(name, suffix):
        fragment = suffix.partition("#")[2]
        return exists(name) and (not fragment or PurePosixPath(name).suffix.casefold() not in MARKDOWN
                                 or unquote(fragment) in anchors(name))

    def candidate(old, new, suffix):
        if not verified_destination(old, new):
            return None
        if valid(new, suffix):
            return new, suffix
        prefix, separator, fragment = suffix.partition("#")
        if separator and PurePosixPath(new).suffix.casefold() in MARKDOWN and exists(new):
            if renamed := anchor_map(old, new).get(unquote(fragment)):
                return new, prefix + "#" + quote(renamed, safe="-._~")
        return None

    @lru_cache(maxsize=None)
    def old_references(name):
        if not baseline:
            return frozenset()
        return frozenset(ref.value for ref in markdown_references(previous_text(name) or ""))

    changes, problems = [], []
    count = scanned = 0
    affected_paths = {name for name, new in mappings.items() if new != name}
    basenames = {posixpath.basename(name).casefold() for name in mappings.keys() | affected | origins.keys()}
    tokens = re.compile("|".join(map(re.escape, sorted(basenames)))) if basenames else None
    if not all_files and tokens is None:
        return changes, problems, count, scanned
    # A single project pass, independent of how many paths changed.
    for name in sorted(names):
        extension = PurePosixPath(name).suffix.casefold()
        is_markdown = extension in MARKDOWN
        if not is_markdown and (not affected_paths or extension not in reference_formats.STRUCTURED | {".py"}):
            continue
        if name == ledger_path:
            continue
        path = reference_paths.current_path(project, relocated.get(name, name)) if not staged else None
        if not staged and (path is None or not path.is_file()):
            continue
        raw = target_text(name).encode("utf-8") if staged else path.read_bytes()
        text = load_text(raw)
        if text is None:
            continue
        if not all_files and name not in affected and name not in origins:
            normalized = unescape(unquote(text)).replace("\\", "").casefold()
            if not tokens.search(normalized):
                continue
        scanned += 1
        edits = []
        immutable = protected(name, text, generated)
        for field in reference_formats.references(text, name, affected_paths):
            if exists(field.value):
                continue
            target = mappings[field.value]
            verified = target and exists(target) and verified_destination(field.value, target)
            if verified and not field.report_only and not immutable and not check:
                edits.append((field.start, field.end, field.replacement(target)))
                continue
            reason = ("protected-document" if immutable else "runtime-path-needs-review" if field.report_only else
                      "repair-required" if verified else "unresolved-reference")
            problems.append({"source": name, "line": text.count("\n", 0, field.start) + 1,
                             "destination": field.value, "code": reason,
                             **({"candidates": [target]} if target else {})})
        for ref in markdown_references(text) if is_markdown else ():
            root_wiki = ref.wiki and not ref.value.startswith(("./", "../", "#"))
            if root_wiki and "/" not in ref.value.partition("#")[0]:
                continue
            source = "_" if root_wiki else name
            current = local_reference(ref.value, source)
            if not current:
                continue
            target, suffix = current
            rewritten = None
            reason = None
            candidates = set()
            current_valid = valid(target, suffix)
            if target in mappings and not current_valid:
                if new := mappings[target]:
                    if found := candidate(target, new, suffix):
                        candidates.add(found)
                if not candidates:
                    reason = "destination-unverified" if mappings[target] else "target-deleted"
            for previous_name in () if root_wiki else origins.get(name, set()):
                if baseline and ref.value not in old_references(previous_name):
                    continue
                if previous := local_reference(ref.value, previous_name):
                    prior_target, _ = previous
                    new = mappings.get(prior_target, prior_target)
                    if new and new != target and (found := candidate(prior_target, new, suffix)):
                        candidates.add(found)
            if history and not current_valid and not candidates and not exists(target):
                if traced := history.trace(target):
                    new, revision = traced
                    if revision:
                        rewritten = history.historical_url(revision, new, suffix)
                        if rewritten:
                            reason = "protected-document" if immutable else None
                    elif found := candidate(target, new, suffix):
                        candidates.add(found)
            if candidates:
                if current_valid or len(candidates) != 1:
                    reason = "ambiguous-destination"
                else:
                    new, new_suffix = next(iter(candidates))
                    rewritten = relative_reference(source, new, new_suffix)
                    reason = "protected-document" if immutable else "repair-required" if check else None
            elif rewritten is None and not current_valid and not reason and (
                all_files or target in mappings or target in affected or name in affected
            ):
                if all_files or target in mappings or target in affected or ref.value not in old_references(name):
                    reason = "unresolved-reference"
            if reason and immutable:
                reason = "protected-document"
            if reason:
                problems.append({"source": name, "line": text.count("\n", 0, ref.start) + 1,
                                 "destination": ref.value, "code": reason,
                                 **({"candidates": sorted(prefix + suffix for prefix, suffix in candidates)} if candidates else {})})
            elif rewritten is not None and rewritten != ref.value:
                edits.append((ref.start, ref.end, escape(rewritten, quote=True) if ref.html else rewritten))
        if edits:
            for start, end, value in sorted(set(edits), reverse=True):
                text = text[:start] + value + text[end:]
            encoding = "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"
            changes.append(doc_network.Change(name, raw, text.encode(encoding)))
            count += len(edits)
    return changes, problems, count, scanned


def staged_issues(project, index=None):
    head = reference_paths.head_at(project)
    names = discover(project, staged=True, index=index)
    rows = reference_paths.changed(project, head, staged=True, index=index)
    return plan(project, rows, names, baseline=head, staged=True, check=True, index=index)[1]


def register(group, action):
    links = action(group, "links", "check and repair project references").add_subparsers(dest="links", required=True)
    action(links, "history", "show verified history for a project path").add_argument("path")
    for name in ("check", "repair"):
        command = action(links, name, f"{name} recognized project references")
        mode = command.add_mutually_exclusive_group(required=name == "repair")
        mode.add_argument("--changed", action="store_true")
        mode.add_argument("--commit")
        command.add_argument("--parent", type=int)
        command.add_argument("--details", action="store_true")
        if name == "repair":
            mode.add_argument("--all", action="store_true")
            mode.add_argument("--move", nargs=2, metavar=("OLD", "NEW"))
            mode.add_argument("--delete", metavar="OLD")
            mode.add_argument("--batch", type=Path)
            command.add_argument("--replacement")
            writing = command.add_mutually_exclusive_group()
            writing.add_argument("--apply", action="store_true")
            writing.add_argument("--dry-run", action="store_true")
        else:
            mode.add_argument("--external", action="store_true", help="check URLs with the configured Lychee module")
            command.add_argument("--staged", action="store_true", help="validate the Git index, not the worktree")


def execute(arguments, project):
    if arguments.links == "history":
        name = portable(arguments.path)
        result = History(project).trace(name)
        return {"ok": result is not None, "path": name,
                **({"destination": result[0], "revision": result[1]} if result else {})}
    check = arguments.links == "check"
    apply = not check and arguments.apply
    staged = check and arguments.staged
    if check and arguments.external:
        if staged or arguments.parent is not None:
            raise Error("--external cannot be combined with --staged or --parent")
        from . import external_tools, modules

        context = modules.context(project, modules.discover(project), "lychee", {"online": True})
        result = external_tools.check_links(context)
        return {"ok": result["remote"]["ok"], **result["remote"]}
    if arguments.parent is not None and not arguments.commit:
        raise Error("--parent requires --commit")
    if staged and arguments.commit:
        raise Error("--staged cannot be combined with --commit")
    if not check and arguments.replacement and not arguments.delete:
        raise Error("--replacement requires --delete")
    with project.project_lock() if apply else nullcontext():
        if git(project.root, "rev-parse", "--show-prefix"):
            raise Error("The project must be at the selected Git repository root")
        names = discover(project, staged=staged)
        head = reference_paths.head_at(project) if arguments.commit or arguments.changed or staged else None
        sha = parent = baseline = None
        later = []
        all_files = False
        if arguments.commit:
            sha, parent, rows = reference_paths.selected(
                project, arguments.commit, 1 if arguments.parent is None else arguments.parent, head)
            baseline = parent
            later = reference_paths.changed(project, sha)
        elif arguments.changed or staged:
            baseline = head
            rows = reference_paths.changed(project, head, staged=staged)
        elif check or arguments.all:
            all_files = True
            baseline = reference_paths.head_at(project) if not check else None
            rows = reference_paths.changed(project, baseline) if not check else []
        else:
            if arguments.move:
                specs = [{"type": "move", "from": arguments.move[0], "to": arguments.move[1]}]
            elif arguments.delete:
                specs = [{"type": "delete", "path": arguments.delete}]
                if arguments.replacement:
                    specs[0]["replacement"] = arguments.replacement
            else:
                try:
                    specs = json.loads(arguments.batch.read_text(encoding="utf-8-sig"))["operations"]
                    if not isinstance(specs, list):
                        raise ValueError
                except (ValueError, KeyError, TypeError):
                    raise Error("Expected a JSON object with an operations array") from None
            rows = reference_paths.explicit(project, specs, names)
        history = History(project) if not check and arguments.all and baseline else None
        changes, problems, count, scanned = plan(project, rows, names, baseline=baseline, subsequent=later,
                                                all_files=all_files, staged=staged, check=check, history=history, selected=sha)
        if apply and changes:
            doc_network.apply(project, changes)
    return {"ok": not problems, "status": "partial" if problems else "success",
            **({"commit": sha, "parent": parent} if sha else {}), "changes_detected": len(rows),
            "files_updated": len(changes) if apply else 0, "links_repaired": count if apply else 0,
            **({"links_planned": count} if not apply and not check else {}),
            **({"files": [change.relative for change in changes]} if changes else {}),
            "unresolved": len(problems), **({"issues": problems if arguments.details else problems[:10]} if problems else {}),
            **({"files_scanned": scanned} if arguments.details else {})}
