"""Classify documentary references and render their changelog presentation."""

import re
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from functools import lru_cache
from hashlib import sha256
from pathlib import PurePosixPath
from posixpath import dirname, join, normpath
from urllib.parse import unquote, urlsplit

from . import changelog, doc_sections, documentation
from .core import Error, portable


CATEGORIES = {
    "milestone": "🎯 Jalons",
    "feature": "🚀 Fonctionnalités",
    "subtask": "🧩 Sous-tâches",
    "prompt": "💬 Prompts et demandes",
    "audit": "🔍 Audits et revues",
    "test": "🧪 Tests et rapports de tests",
    "design": "🏗️ Conception et architecture",
    "specification": "📋 Spécifications",
    "documentation": "📚 Documentation",
    "decision": "📐 Décisions techniques",
    "migration": "📦 Migrations",
    "other": "🔗 Autres références",
}
DOCUMENT_TYPES = {
    "decision": "decision", "design": "design", "architecture": "design",
    "review": "audit", "guide": "documentation", "discussion": "documentation",
    "reference": "documentation",
    "milestone": "milestone", "feature": "feature", "prompt": "prompt", "specification": "specification",
    "subtask": "subtask",
    "prompt_fragment": "prompt", "prompt_synthesis": "prompt",
    "technical_design": "design", "audit": "audit", "tests": "test", "validation": "test",
    "migration_report": "migration", "request": "prompt", "progress": "documentation",
}
DIRECTORIES = {
    "prompts": "prompt", "audits": "audit", "reviews": "audit", "tests": "test",
    "test-reports": "test", "design": "design", "architecture": "design",
    "specs": "specification", "specifications": "specification", "decisions": "decision",
    "migration": "migration", "migrations": "migration", "guides": "documentation",
    "reference": "documentation", "discussions": "documentation", "tags": "documentation",
}
STEMS = {
    "prompt": "prompt", "audit": "audit", "tests": "test", "test": "test", "design": "design",
    "architecture": "design", "spec": "specification", "specs": "specification", "specification": "specification",
    "decision": "decision", "migration": "migration", "requests": "prompt",
    "progress": "documentation",
}
ROADMAP_PATH = re.compile(r"(M[0-9]+)(?:-[^/]+)?/(?:((?:F)[0-9]+)(?:-[^/]+)?/)?", re.IGNORECASE)
GENERIC = re.compile(r"R[ée]f[ée]rence\s+[0-9]+", re.IGNORECASE)
GROUPS = {f"**{label} :**" for label in CATEGORIES.values()}
LEGACY_GROUPS = {"**📝 Prompts :**": "**💬 Prompts et demandes :**", "**🔄 Guides de migration :**": "**📦 Migrations :**"}
GROUP_HEADING = re.compile(r"^\*\*[^*]+ :\*\*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
BOUNDARY = re.compile(r"^ {0,3}(?:#{1,6}(?:\s|$)|<!--|(?:[-*_][ \t]*){3,}$|\*\*.+\*\*[ \t]*$)")
ESCAPE_LABEL = re.compile(r"[\\\[\]`*_&<>!]|[\x00-\x1f\x7f-\x9f\u2028\u2029]")


@dataclass(frozen=True)
class Reference:
    destination: str
    path: str | None
    name: str
    category: str
    document_id: str | None = None
    milestone: str | None = None
    feature: str | None = None


@dataclass(frozen=True)
class Link:
    reference: Reference
    destination: str
    label: str | None = None


def classify(path, metadata, roadmap_ids, documentation_path):
    stem = path.stem.casefold()
    milestone, feature = roadmap_ids
    if metadata:
        # A registered guide can declare its subject through the existing tags.
        if metadata["type"] == "guide" and ("migration" in metadata["tags"]
                                              or re.search(r"(?:^|[-_])(?:migration|migrer)(?:[-_]|$)", stem)):
            return "migration"
        if category := DOCUMENT_TYPES.get(metadata["type"]):
            return category
    if feature and stem in {feature.casefold(), feature.rsplit("-", 1)[-1].casefold()}:
        return "feature"
    if milestone and stem == milestone.casefold():
        return "milestone"
    if path.parts and path.parts[0].casefold() == "openspec":
        if stem == "design":
            return "design"
        if stem in {"proposal", "tasks", "spec"} or "specs" in path.parts:
            return "specification"
    for folder in reversed(path.parts[:-1]):
        if folder.casefold() in DIRECTORIES:
            return DIRECTORIES[folder.casefold()]
    if stem in STEMS:
        return STEMS[stem]
    for prefix, category in (("test_", "test"), ("test-", "test"), ("audit-", "audit"),
                             ("prompt-", "prompt"), ("migration-", "migration")):
        if stem.startswith(prefix):
            return category
    return "documentation" if milestone or path.is_relative_to(documentation_path) else "other"


class Resolver:
    def __init__(self, project, changelog_path, content, at=None):
        self.project = project
        self.changelog_path = changelog_path
        self.at = at
        self.valid = changelog.reference_checker(project, changelog_path, content, at)
        self.resolve = lru_cache(maxsize=None)(self.resolve)
        self.metadata = lru_cache(maxsize=None)(self.metadata)

    def metadata(self, relative):
        try:
            if self.at:
                text = changelog.snapshot(self.project.root, self.at, relative)
                return documentation.parse_markdown_metadata(text) if text is not None else None
            local = self.project.path(relative)
            return documentation.markdown_metadata(local) if local.is_file() else None
        except (Error, OSError, UnicodeError):
            return None

    def resolve(self, destination):
        parsed = urlsplit(destination)
        if parsed.scheme or parsed.netloc:
            return Reference(destination, None, PurePosixPath(unquote(parsed.path)).name or parsed.hostname or destination,
                             "other")
        relative = normpath(join(dirname(self.changelog_path), unquote(parsed.path))) if parsed.path else self.changelog_path
        if relative != ".":
            relative = portable(relative)
        path = PurePosixPath(relative)
        metadata = self.metadata(relative) if path.suffix.casefold() == ".md" else None
        doc_path = self.project.logical("documentation")
        prefix = doc_path + "/roadmap/"
        milestone = feature = None
        if relative.startswith(prefix):
            if match := ROADMAP_PATH.match(relative[len(prefix):]):
                milestone = match[1].upper()
                feature = f"{milestone}-{match[2].upper()}" if match[2] else None
            elif re.fullmatch(r"M[0-9]+", path.stem, re.IGNORECASE):
                milestone = path.stem.upper()
        if metadata and (owner := metadata.get("owner")):
            milestone = owner.split("-", 1)[0]
            feature = owner if owner != milestone else None
        return Reference(destination, relative, path.name or self.project.root.name,
                         classify(path, metadata, (milestone, feature), doc_path), metadata["id"] if metadata else None,
                         milestone, feature)

    def from_path(self, path):
        if any(ord(char) < 32 for char in path):
            raise ValueError("Invalid reference")
        href = changelog.project_reference_href(path, self.changelog_path)
        if any(c in href for c in "<> ") or not self.valid(href):
            raise ValueError("Invalid reference")
        return Link(self.resolve(href), f"<{href}>")


def escape_label(value):
    return ESCAPE_LABEL.sub(
        lambda match: "\\" + match[0] if match[0].isascii() and match[0].isprintable()
        else f"&#{ord(match[0])};", value,
    )


def link_parts(line):
    match = re.fullmatch(r"[-*+] (.+)", line)
    if match is None or (link := changelog.LINK.fullmatch(match[1])) is None or match[1].startswith("!"):
        raise ValueError("unsupported-reference")
    return link.groups()


def read_link(line, resolver, *, validate=True):
    label, angled, plain = link_parts(line)
    href = angled or plain
    review = re.match(r"REV-[0-9]{3,}(?=\s|$)", label)
    if validate and not resolver.valid(href, review[0] if review else None):
        raise ValueError("broken-reference")
    ref = resolver.resolve(href)
    if generated_label(label, ref, resolver):
        label = None
    return Link(ref, f"<{href}>" if angled else href, label)


def display_name(ref):
    return doc_sections.reference_label(ref.name) if ref.path else ref.name


def generated_label(label, ref, resolver):
    if GENERIC.fullmatch(label):
        return True
    if not ref.path:
        return False
    path = PurePosixPath(ref.path)
    names = {path.name, path.stem}
    metadata = resolver.metadata(ref.path) if path.suffix.casefold() == ".md" else None
    for key in ("moved_from", "legacy_source"):
        if origin := (metadata or {}).get(key, {}).get("path"):
            previous = PurePosixPath(origin)
            names.update({previous.name, previous.stem})
    if ref.document_id:
        identifier = ref.document_id.rsplit(":", 1)[-1]
        names.add(identifier + path.suffix)
        if metadata:
            names.add(f"{ref.document_id} — {metadata['title']}")
    for name in names:
        display = escape_label(name)
        if label.casefold() == display.casefold() or any(
            label == display + " — " + escape_label("/".join(path.parts[i:-1]) or ".")
            for i in range(len(path.parts))
        ):
            return True
    return False


def labels(links):
    links = tuple(links)
    paths = defaultdict(set)
    for link in links:
        ref = link.reference
        if ref.path:
            paths[display_name(ref).casefold()].add(ref.path)

    for link in links:
        ref = link.reference
        candidates = paths[display_name(ref).casefold()]
        yield link.label or escape_label(doc_sections.reference_label(ref.path, candidates)
                                         if ref.path else display_name(ref))


def render(links, *, annotated=()):
    groups = defaultdict(list)
    links = list(dict.fromkeys(links))
    ordered = sorted(zip(links, labels(links)), key=lambda row: (
        row[0].reference.name.casefold(), row[0].reference.path or "", row[0].destination, row[1]
    ))
    for link, label in ordered:
        line = f"- [{label}]({link.destination})"
        groups[link.reference.category].append(line)
    if annotated:
        groups["other"].extend(sorted(annotated))
    lines = []
    for category, title in CATEGORIES.items():
        if category in groups:
            lines.extend([f"**{title} :**", "", *groups[category], ""])
    return lines[:-1]


def blocks(text):
    """Yield spans of reference bodies, excluding their surrounding blank lines."""
    lines = text.splitlines(keepends=True)
    tokens = [line.rstrip("\r\n") for line in lines]
    if tokens:
        tokens[0] = tokens[0].removeprefix("\ufeff")
    fence = None
    comment = False
    start = None
    subject = None
    for i, line in enumerate([*tokens, "##"]):
        if comment and i < len(tokens):
            comment = "-->" not in line
            continue
        if fence and i < len(tokens):
            token = FENCE.match(line)
            if token and token[1].startswith(fence) and not token[2].strip():
                fence = None
            continue
        if start is not None and BOUNDARY.match(line) and not line.endswith(" :**"):
            end = i
            while end > start and not tokens[end - 1].strip():
                end -= 1
            yield start, end, subject, tokens[start:end]
            start = None
        if token := FENCE.match(line):
            fence = token[1]
        elif line.lstrip().startswith("<!--") and "-->" not in line:
            comment = True
        elif marker := changelog.MARKER.fullmatch(line):
            subject = marker[1]
        elif line == changelog.END:
            subject = None
        elif line in changelog.REFERENCE_HEADINGS:
            start = i + 1
            while start < len(tokens) and not tokens[start].strip():
                start += 1


def fingerprint(lines):
    return sha256("\n".join(lines).encode("utf-8")).hexdigest()


def destinations(lines):
    return Counter(link_parts(line)[1:] for line in dict.fromkeys(lines) if line.strip() and not GROUP_HEADING.fullmatch(line))


def presentation_signature(markdown):
    """Keep the original links and prose while ignoring category presentation."""
    lines = markdown.splitlines(keepends=True)
    references = []
    for start, end, _, body in reversed(list(blocks(markdown))):
        references.append(Counter(line for line in body if line.strip() and not GROUP_HEADING.fullmatch(line)))
        del lines[start:end]
    return "".join(lines), references


def describe(markdown, resolver):
    references = {}
    for _, _, _, body in blocks(markdown):
        for line in body:
            try:
                reference = read_link(line, resolver, validate=False).reference
            except (ValueError, Error):
                continue
            references.setdefault(reference.destination, asdict(reference))
    return list(references.values())


def redirect_link(line, redirects):
    try:
        label, angled, plain = link_parts(line)
    except ValueError:
        return line
    if not (destination := redirects.get(angled or plain)):
        return line
    return f"{line[:2]}[{label}](<{destination}>)"


def refresh_labels(text, resolver):
    """Refresh generated captions without rewriting the qualified reference blocks."""
    lines = text.splitlines(keepends=True)
    for start, end, _, body in reversed(list(blocks(text))):
        recognized = []
        grouped = False
        complete = True
        for offset, line in enumerate(body):
            if line in GROUPS or line in LEGACY_GROUPS:
                grouped = True
                continue
            if not line.strip():
                continue
            try:
                link = read_link(line, resolver, validate=False)
            except (ValueError, Error):
                complete = False
                continue
            recognized.append((start + offset, link))
        if grouped and complete and recognized:
            first = lines[start]
            last = lines[end - 1]
            newline = first[len(first.rstrip("\r\n")):] or "\n"
            ending = last[len(last.rstrip("\r\n")):]
            lines[start:end] = [newline.join(render(link for _, link in recognized)) + ending]
            continue
        for (index, link), label in zip(recognized, labels(link for _, link in recognized)):
            if link.label is None and link.reference.path:
                original = lines[index]
                ending = original[len(original.rstrip("\r\n")):]
                lines[index] = f"{original[:2]}[{label}]({link.destination}){ending}"
    return "".join(lines)


def redirect_inline(text, redirects):
    pattern = re.compile(r"\]\((?:<([^<>\r\n]+)>|([^\s()<>]+))\)")
    fence = None
    output = []
    for line in text.splitlines(keepends=True):
        value = line.rstrip("\r\n")
        boundary = FENCE.fullmatch(value)
        if boundary:
            marker, trailing = boundary.groups()
            if fence is None:
                fence = marker
            elif marker.startswith(fence) and not trailing.strip():
                fence = None
        elif fence is None and not line.startswith(("    ", "\t")):
            def replace(match):
                destination = redirects.get(match[1] or match[2])
                if destination and value[:match.start()].count("`") % 2 == 0:
                    return f"](<{destination}>)"
                return match[0]

            line = pattern.sub(replace, line)
        output.append(line)
    return "".join(output)


def apply_display(text, replacements, redirects=None):
    redirects = redirects or {}
    if not replacements and not redirects:
        return text
    lines = text.splitlines(keepends=True)
    for start, end, _, body in reversed(list(blocks(text))):
        effective = [redirect_link(line, redirects) for line in body] if redirects else body
        rendered = effective
        if replacement := replacements.get(fingerprint(body)):
            try:
                rendered = [redirect_link(line, redirects) for line in replacement.split("\n")]
                if not body or destinations(effective) != destinations(rendered):
                    raise ValueError
            except ValueError:
                raise Error("Invalid changelog reference display replacement") from None
        if rendered != body:
            first = lines[start]
            newline = first[len(first.rstrip("\r\n")):] or "\n"
            last = lines[end - 1]
            ending = last[len(last.rstrip("\r\n")):]
            lines[start:end] = [newline.join(rendered) + ending]
    text = "".join(lines)
    return redirect_inline(text, redirects) if redirects else text
