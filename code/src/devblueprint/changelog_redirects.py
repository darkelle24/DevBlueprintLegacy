"""Resolve removed references through verified native lifecycle imports."""

from collections import defaultdict
from functools import cached_property, lru_cache
from hashlib import sha256
from html import escape
from io import BytesIO
from pathlib import PurePosixPath
from urllib.parse import quote, urlsplit, urlunsplit

from . import changelog, document_links, documentation, git_standard as git, reference_paths
from .core import Error


def verified_link_repair(project, at, source, target, previous, current):
    from .document_naming import is_normalization

    @lru_cache(maxsize=None)
    def metadata(path):
        text = changelog.snapshot(project.root, at, path)
        return documentation.parse_markdown_metadata(text) if text is not None else None

    if reference_paths.private(source) or reference_paths.private(target) or not is_normalization(
        project, source, target, metadata
    ):
        return False

    if previous.startswith(b"\xef\xbb\xbf") != current.startswith(b"\xef\xbb\xbf"):
        return False
    before, after = (data.decode("utf-8-sig") for data in (previous, current))
    old_links = list(document_links.markdown_references(before))
    new_links = list(document_links.markdown_references(after))
    if len(old_links) != len(new_links):
        return False

    # Replay only the deterministic URL edits. All other text must match the Git blob.
    for old, new in reversed(list(zip(old_links, new_links))):
        href = after[new.start:new.end]
        if href == before[old.start:old.end]:
            continue
        if (old.html, old.wiki) != (new.html, new.wiki):
            return False
        root_wiki = old.wiki and not old.value.startswith(("./", "../", "#"))
        old_base, new_base = ("_", "_") if root_wiki else (source, target)
        first = document_links.local_reference(old.value, old_base)
        second = document_links.local_reference(new.value, new_base)
        if not first or not second or first[1] != second[1]:
            return False
        if first[0] == second[0]:
            if PurePosixPath(old_base).parent == PurePosixPath(new_base).parent:
                return False
        elif not is_normalization(project, first[0], second[0], metadata):
            return False
        expected = document_links.relative_reference(new_base, *second)
        if href != (escape(expected, quote=True) if old.html else expected):
            return False
        before = before[:old.start] + href + before[old.end:]
    return before == after


def verified_move(resolver, old, new):
    """Verify provenance at the move, separately from current destination validity."""
    first, second = urlsplit(old), urlsplit(new)
    if first.scheme or first.netloc or second.scheme or second.netloc:
        return False
    if (first.query, first.fragment) != (second.query, second.fragment) or not resolver.valid(new):
        return False
    source, target = resolver.resolve(old).path, resolver.resolve(new).path
    if not source or not target or source == target or (source.casefold() != target.casefold() and resolver.valid(old)):
        return False
    project = resolver.project
    root = project.root
    head = resolver.at or git.revision(root, "HEAD", empty=True)
    if not head:
        return False
    try:
        if not resolver.at:
            original, destination = project.path(source), project.path(target)
            if (original.exists() and original.resolve().relative_to(root).as_posix() == source
                    or not destination.is_file() or destination.resolve().relative_to(root).as_posix() != target):
                return False
        source_at = head
        previous = changelog.snapshot_bytes(root, source_at, source)
        if previous is None:
            removals = reference_paths.removals(project, source, head)
            if len(removals) != 1:
                return False
            renamed = removals[0]
            source_at = git.revision(root, renamed + "^1")
            previous = changelog.snapshot_bytes(root, source_at, source)
            moved = changelog.snapshot_bytes(root, renamed, target)
            if moved is None or changelog.snapshot_bytes(root, source_at, target) is not None:
                return False  # The destination must first appear on the deletion edge.
            if renamed != head and git.output(root, "log", "-1", "--no-patch", "--first-parent",
                                              "--diff-merges=first-parent", "--no-renames", "--diff-filter=DT",
                                              "--format=%H", f"{renamed}..{head}", "--", ":(literal)" + target):
                return False  # A removed or replaced path no longer has the same provenance.
        elif resolver.at:
            return False  # Both paths still exist in the requested Git snapshot.
        else:
            moved = destination.read_bytes()
        if previous is None:
            return False
        previous, moved = (data.replace(b"\r\n", b"\n") for data in (previous, moved))
        if previous == moved:
            return True
        if any(PurePosixPath(path).suffix.casefold() not in document_links.MARKDOWN for path in (source, target)):
            return False
        before = documentation.parse_markdown_metadata(previous.decode("utf-8-sig"))
        if before:
            after = documentation.parse_markdown_metadata(moved.decode("utf-8-sig"))
            return bool(after and before["id"] == after["id"] and before["type"] == after["type"])
        if source_at == head and changelog.snapshot_bytes(root, source_at, target) is not None:
            return False
        return verified_link_repair(project, source_at, source, target, previous, moved)
    except (Error, OSError, ValueError):
        return False


class Imports:
    def __init__(self, resolver, head=None):
        self.resolver = resolver
        self.project = resolver.project
        self.head = head or resolver.at
        self.resolve = lru_cache(maxsize=None)(self.resolve)

    @cached_property
    def candidates(self):
        from .lifecycle import records

        path = self.project.logical("documentation")
        result = defaultdict(list)
        if self.resolver.at:
            files = git.output(self.project.root, "ls-tree", "-r", "--name-only", "-z", self.resolver.at,
                               "--", ":(literal)" + path).split("\0")
            indexed = ((file, self.resolver.metadata(file)) for file in files if file.lower().endswith(".md"))
        else:
            rows, issues = records(self.project)
            if issues:
                return result
            indexed = ((f"{path}/{file}", meta) for file, meta in rows.values())
        for file, meta in indexed:
            for kind in ("legacy_source", "moved_from"):
                if meta and (origin := meta.get(kind)):
                    result[origin["path"]].append((file, origin, kind))
        return result

    def resolve(self, destination):
        try:
            parsed = urlsplit(destination)
            if parsed.scheme or parsed.netloc or not parsed.path:
                return None
            relative = self.resolver.resolve(destination).path
            if relative is None:
                return None
            root = self.project.root
            head = self.head or git.revision(root, "HEAD", empty=True)
            if not head:
                return None
            # Do not replace a document that still exists, even if its fragment is broken.
            if self.resolver.valid(parsed.path):
                return None
            candidates = self.candidates.get(relative, [])
            if len(candidates) != 1:
                return None
            path, origin, kind = candidates[0]
            parent = git.output(root, "log", "-1", "--first-parent", "-m", "--format=%P", "--diff-filter=D",
                                head, "--", ":(literal)" + relative).split()
            source = changelog.snapshot_bytes(root, parent[0] if parent else head, relative)
            if source is None or sha256(source).hexdigest() != origin["sha256"]:
                return None
            target = (changelog.snapshot_bytes(root, self.resolver.at, path) if self.resolver.at
                      else self.project.require(path).read_bytes())
            if target is None:
                return None
            if kind == "legacy_source":
                from .roadmap_structure import GENERATED

                with BytesIO(target) as stream:
                    if (len(source) != origin["byte_length"] or documentation.read_front_matter(stream) is None
                            or stream.read(len(source) + 1) != b"\n" + source
                            or GENERATED.sub(b"", stream.read()).strip()):
                        return None
            else:
                prior = documentation.parse_markdown_metadata(source.decode("utf-8"))
                current = self.resolver.metadata(path)
                if not prior or not current or prior["title"].casefold() != current["title"].casefold():
                    return None
            href = changelog.project_reference_href(quote(path, safe="/"), self.resolver.changelog_path)
            candidate = urlunsplit(("", "", href, parsed.query, parsed.fragment))
            return candidate if self.resolver.valid(candidate) else None
        except (Error, OSError, UnicodeError, ValueError):
            return None


def verified(project, path, text, redirects, at=None):
    if redirects:
        from .changelog_references import Resolver

        imports = Imports(Resolver(project, path, text, at=at))
        issues = [{"code": "unverified-reference-redirect", "reference": old}
                  for old, new in redirects.items() if imports.resolve(old) != new
                  and not verified_move(imports.resolver, old, new)]
        if issues:
            raise Error("References no longer match their verified native import", result={"issues": issues})
    return redirects
