"""First-parent history coverage and safe context for editorial changelog work."""

from __future__ import annotations

import json
import re
import tomllib
import unicodedata
from functools import lru_cache
from posixpath import dirname, join, normpath, relpath
from urllib.parse import quote, unquote, urlsplit
from xml.etree import ElementTree

from .versions import parse as semver
from .core import Error, Project, bundled, portable
from .documentation import parse_markdown_metadata
from .git_standard import (
    QUALIFIER, SHA, Commit, Policy, boundary, changed, commit, empty_main, history, committed_message, message_trailers,
    normalize_emoji, output, qualification, query, require_full_history, revision, version_sources,
)


MARKER = re.compile(r"^<!-- blueprint:commit(?: |=)([a-f0-9]+) -->$")
END = "<!-- blueprint:end -->"
QUALIFIED = re.compile(QUALIFIER)
LINK = re.compile(r"!?\[((?:\\[^\n]|[^\\\]\n])+)\]\((?:<([^<>\n]+)>|([^()\s]+))\)")
REFERENCE_SECTION = "Références et traçabilité"
REFERENCE_HEADINGS = {f"{'#' * level} {REFERENCE_SECTION}" for level in range(2, 7)} | {
    f"**{REFERENCE_SECTION}**"
}


def snapshot_bytes(root, sha: str, path: str) -> bytes | None:
    path = portable(path)
    entry = output(root, "ls-tree", "-z", sha, "--", ":(literal)" + path)
    if not entry:
        return None
    metadata = entry.partition("\t")[0].split()
    if len(metadata) != 3 or metadata[0] not in {"100644", "100755"} or metadata[1] != "blob":
        raise Error("Version source must be an ordinary file in Git")
    # Git for Windows may stat a long '<sha>:<path>' argument as a filename.
    blob = query(root, "cat-file", "blob", metadata[2], binary=True)
    if blob.returncode:
        raise Error("Git could not read the requested file from the commit")
    return blob.stdout


def snapshot(root, sha: str, path: str) -> str | None:
    contents = snapshot_bytes(root, sha, path)
    return contents.decode("utf-8-sig").replace("\r\n", "\n") if contents is not None else None


def version(root, rules: Policy, sha: str | None, *, spec: dict | None = None) -> tuple[str | None, str]:
    spec = rules.data["version"] if spec is None else spec
    kind = spec["format"]
    if kind == "none":
        return None, "disabled"
    if sha is None:
        return None, "absent"
    try:
        contents = snapshot(root, sha, spec["path"])
        if contents is None:
            return None, "absent"
        if kind == "text":
            value = contents.strip()
        elif kind == "pattern":
            matches = re.findall(spec["key"], contents, re.MULTILINE)
            value = matches[0] if len(matches) == 1 else None
        elif kind == "csproj":
            if "<!DOCTYPE" in contents.upper():
                return None, "unknown"
            key = spec.get("key", "Version")
            choices = {node.text.strip() for node in ElementTree.fromstring(contents).iter()
                       if node.tag.split("}")[-1] == key and node.text}
            value = next(iter(choices)) if len(choices) == 1 else None
        else:
            value = json.loads(contents) if kind == "json" else tomllib.loads(contents)
            for key in spec["key"].split("."):
                value = value[key]
        return (value, "known") if semver(value) else (None, "unknown")
    except (Error, ValueError, KeyError, TypeError, ElementTree.ParseError):
        return None, "unknown"


def commit_link(root, sha: str) -> str | None:
    result = query(root, "config", "--get", "remote.origin.url")
    if result.returncode:
        return None
    # Never emit the origin URL, credentials, query, or fragments.
    match = re.fullmatch(r"(?:https://(?:[^/\s]+@)?|(?:ssh://)?git@)"
                         r"([A-Za-z0-9.-]+)[:/]([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", result.stdout.strip())
    if not match or match[2] in {".", ".."} or match[3].removesuffix(".git") in {"", ".", ".."}:
        return None
    host = match[1].lower()
    if host != "github.com":
        forgejo = query(root, "config", "--get-all", "devblueprint.forgejoHost")
        if forgejo.returncode or host not in forgejo.stdout.lower().splitlines():
            return None
    return f"https://{host}/{match[2]}/{match[3].removesuffix('.git')}/commit/{sha}"


def preserves_log(before: str, after: str, *, allow_correction: bool = False) -> bool:
    old_entries, _ = entries(before.lstrip("\ufeff"), preserve_fences=True)
    new_entries, new_issues = entries(after.lstrip("\ufeff"), preserve_fences=True)
    def archive(text):
        before_end, marker, tail = text.partition(END)
        if not marker and re.search(r"(?m)^\s*(?:## |[-*+] )", before_end):
            tail = before_end
        return re.sub(r"(?m)^<!-- markdownlint-(?:enable|disable) [^\n]* -->\n?", "", tail).strip()

    old_archive = archive(before)
    new_archive = archive(after)
    if new_issues or not old_entries.keys() <= new_entries.keys() or (old_archive and old_archive != new_archive):
        return False
    return allow_correction or all(
        "\n".join(lines).strip() == "\n".join(new_entries[sha]).strip() for sha, lines in old_entries.items()
    )


def details(project: Project, rules: Policy, item: Commit, *, read_version=None) -> dict:
    source = project.root
    lookup = read_version or (lambda sha: version(source, rules, sha))
    previous, previous_state = lookup(item.parents[0] if item.parents else None)
    current, state = lookup(item.sha)
    result = committed_message(project.root, rules, item)
    is_version_change = bool(item.parents and state == "known" and previous_state != "unknown" and current != previous)
    from . import changelog_archives, git_sessions, release_ledger as ledger

    path = rules.data["changelog"]["path"]
    touched = changed(source, item)
    ledger_path = ledger.source_path(project)
    archived = {name for name in touched if name == changelog_archives.INDEX
                or re.fullmatch(r"changelog/CHANGELOG-V[0-9]+\.md", name)}
    structured_only = touched in ({ledger_path}, {path, ledger_path})
    maintenance_candidate = (
        rules.data["changelog"]["maintenance_exemption"]
        and ((len(item.parents) > 1 and result["type"] == "merge")
             or (result["type"], result["scope"]) == ("docs", "changelog"))
        and result["ok"] and not result["breaking"]
        and (touched == {path} or structured_only or (bool(archived) and touched <= archived | {path, ledger_path}))
    )
    guarded = maintenance_candidate or ledger_path in touched
    protected = True
    declared = git_sessions.technical(item)
    verified = False
    if declared == "changelog":
        verified = git_sessions.changelog_target(project, rules, item) is not None
    elif declared == "maintenance":
        verified = git_sessions.terminal_valid(project, rules, item)
    if guarded and item.parents:
        previous_data = ledger.load(project, item.parents[0])
        current_data = ledger.load(project, item.sha)
        index = ledger.positions(history(source, rules, at=item.sha)) if previous_data or current_data else {}
        before = ledger.projection(previous_data, index) if previous_data else snapshot(source, item.parents[0], path) or ""
        allow_correction = maintenance_candidate and any(
            re.match(r"Changelog-Correction: [ \t]*\S", line) for line in message_trailers(item.message)
        )
        if current_data:
            protected = ledger.preserves_adoption(before, current_data, index, allow_correction=allow_correction)
            if previous_data:
                protected = protected and ledger.preserves_published(previous_data, current_data,
                                                                   allow_correction=allow_correction)
            if protected and maintenance_candidate and archived:
                combined = ledger.render_history(project, rules, current_data, index, read_version=lookup, at=item.sha)
                views, _ = changelog_archives.render(project, rules, current_data, index, combined,
                                                     read_version=lookup, at=item.sha)
                protected = (archived <= views.keys() and all(snapshot(source, item.sha, name) == expected
                                                              for name, expected in views.items()))
        elif not previous_data and ledger_path not in touched:
            after = snapshot(source, item.sha, path) or ""
            protected = not archived and preserves_log(before, after, allow_correction=allow_correction)
        else:
            protected = False
    return {
        "sha": item.sha, "parents": list(item.parents), "merge": len(item.parents) > 1, "date": item.date,
        "type": result["type"] if result["type"] in rules.data["types"] else None,
        "emoji": result["emoji"], "breaking": result["breaking"], "breaking_gitmoji": result["breaking_gitmoji"],
        "version": current, "previous_version": previous, "version_changed": is_version_change,
        "version_uncertain": state in {"unknown", "absent"} and rules.data["version"]["format"] != "none"
        or previous_state == "unknown",
        "commit_link": commit_link(source, item.sha),
        "maintenance": verified if declared else maintenance_candidate and protected,
        "invalid_technical_commit": bool(declared and not verified),
        "maintenance_altered_history": guarded and not protected,
        "commands": [
            f"git show --no-patch --format=fuller {item.sha}",
            f"git diff --name-status --find-renames {item.parents[0]} {item.sha}" if item.parents
            else f"git show --format= --name-status --find-renames {item.sha}",
            f"git diff --find-renames {item.parents[0]} {item.sha}" if item.parents
            else f"git show --format= --find-renames {item.sha}",
            *([f"git log --format='%h %s' {item.parents[0]}..{item.sha}"] if len(item.parents) > 1 else []),
        ],
    }


def entries(text: str, *, preserve_fences: bool = False) -> tuple[dict[str, list[str]], list[dict]]:
    blocks: dict[str, list[str]] = {}
    issues = []
    current = None
    closed = False
    fence = None
    for number, line in enumerate(text.splitlines(), 1):
        if fenced := re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line):
            token, suffix = fenced.groups()
            if fence is None:
                fence = token
            elif token.startswith(fence) and not suffix.strip():
                fence = None
            if current is not None and preserve_fences:
                current.append(line)
            continue
        if fence is not None:
            if current is not None and preserve_fences:
                current.append(line)
            continue
        if line == END:
            if closed:
                issues.append({"code": "duplicate-end", "line": number})
            closed = True
            current = None
        elif line.lstrip().startswith("<!-- blueprint:commit"):
            match = MARKER.fullmatch(line)
            current = None
            if not match or not SHA.fullmatch(match[1]) or closed:
                issues.append({"code": "invalid-marker", "line": number})
            elif match[1] in blocks:
                issues.append({"code": "duplicate-sha", "sha": match[1], "line": number})
            else:
                current = blocks.setdefault(match[1], [])
        elif current is not None:
            current.append(line)
    if blocks and not closed:
        issues.append({"code": "missing-end-marker"})
    return blocks, issues


CATEGORIES = (
    "Changes", "Changements", "Added", "Changed", "Deprecated", "Removed", "Fixed", "Security",
    "Performance", "Tests", "Documentation", "Infrastructure", "Compatibility",
)


def section_present(lines: list[str], names: tuple[str, ...]) -> bool:
    for index, line in enumerate(lines):
        if any(line in (f"**{name}**", f"#### {name}") for name in names):
            body = (candidate.strip() for candidate in lines[index + 1:] if candidate.strip())
            following = next(body, "")
            if following.startswith("**BREAKING CHANGE**"):
                following = following.removeprefix("**BREAKING CHANGE**").lstrip() or next(body, "")
            if following and not following.startswith(("**", "#", "<!--", "---")):
                return True
    return False


def qualified_changes(text: str, *, multiple: bool = True) -> tuple[list[tuple], str]:
    items = []
    while match := QUALIFIED.match(text):
        items.append(match.groups())
        text = text[match.end():]
        if text.startswith(": ") and text[2:].strip():
            return items, text[2:]
        if not multiple or not text.startswith(", "):
            break
        text = text[2:]
    return [], ""


def editorial_qualifications(text: str, rules: Policy, *, multiple: bool, breaking: bool = False) -> list[str]:
    items, _ = qualified_changes(text, multiple=multiple)
    emojis = []
    for emoji, kind, scope, bang in items:
        _, issues = qualification(rules, emoji, kind, scope, bool(bang or breaking), editorial=True)
        if issues:
            return []
        emojis.append(normalize_emoji(emoji))
    return emojis


def detailed_failures(lines: list[str], heading: str, item: dict, rules: Policy) -> list[str]:
    from .changelog_references import GROUP_HEADING

    failures = []
    if not item["version_changed"] and (
        not heading.startswith("### ") or not editorial_qualifications(heading[4:], rules, multiple=False,
                                                                       breaking=item["breaking"])
    ):
        failures.append("invalid-detailed-heading")
    if not section_present(lines, ("Résumé",)):
        failures.append("missing-entry-summary")
    categories = {normalize_emoji(rules.emoji(name)) for names in rules.data["types"].values() for name in names}
    breaking_glyph = normalize_emoji(rules.emoji("boom"))
    breaking_details = item["breaking"]
    section = None
    category = None
    changes = summary = section_items = 0
    for line in [*lines, "#### " + REFERENCE_SECTION]:
        if section == f"#### {REFERENCE_SECTION}" and GROUP_HEADING.fullmatch(line):
            continue
        if line.startswith(("## ", "### ", "#### ", "**")):
            if category is not None and not section_items:
                failures.append("empty-change-category")
            section = line
            category = None
            section_items = 0
            if line.startswith("#### "):
                label = line[5:]
                if label not in {REFERENCE_SECTION, "Résumé", "Breaking", "Compatibility", "Compatibilité et migration"}:
                    emoji, _, name = label.partition(" ")
                    category = normalize_emoji(emoji)
                    if category not in categories or not name.strip():
                        failures.append("invalid-change-category")
        elif line.startswith(("- ", "* ", "+ ")):
            if section == "### Résumé de la version":
                summary += 1
                if not editorial_qualifications(line[2:], rules, multiple=True, breaking=item["breaking"]):
                    failures.append("invalid-version-summary-line")
            elif category is not None:
                changes += 1
                section_items += 1
                emojis = editorial_qualifications(line[2:], rules, multiple=True, breaking=item["breaking"])
                if category not in emojis:
                    failures.append("invalid-detailed-change")
                if breaking_glyph in emojis or "!" in line.split(": ", 1)[0]:
                    breaking_details = True
                    if item.get("breaking_gitmoji"):
                        changes_in_line, _ = qualified_changes(line[2:])
                        if not any(normalize_emoji(emoji) == breaking_glyph and bang
                                   for emoji, _, _, bang in changes_in_line):
                            failures.append("breaking-change-requires-boom-and-bang")
            elif section != f"#### {REFERENCE_SECTION}":
                failures.append("unclassified-change")
        elif line.strip() and not line.startswith("  ") and (category is not None or section == "### Résumé de la version"):
            failures.append("expected-change-list-item")
    if not changes:
        failures.append("missing-changes")
    if item["version_changed"]:
        if next((line for line in lines if line.strip()), "") != "---":
            failures.append("missing-version-rule")
        if not 1 <= summary <= 5 or lines.count("### Résumé de la version") != 1:
            failures.append("invalid-version-summary-size")
    if breaking_details and item.get("breaking_gitmoji") and not any("**BREAKING CHANGE**" in line for line in lines):
        failures.append("missing-breaking-change-marker")
    if breaking_details and not section_present(lines, ("Breaking", "Compatibility", "Compatibilité et migration")):
        failures.append("missing-breaking-description")
    return list(dict.fromkeys(failures))


def validate_entry(lines: list[str], item: dict, rules: Policy, *, resolve_prefix) -> list[str]:
    heading = next((line for line in lines if line.strip() and line.strip() != "---"), "")
    failures = []
    sha = item["sha"]
    if f"Date : {item['date']}" not in lines:
        failures.append("incorrect-commit-date")
    commit_field = next((line[9:] for line in lines if line.startswith("Commit : ")), "")
    match = re.fullmatch(r"(\[)?\x60([a-f0-9]{7,64})\x60(?(1)\]\(([^)]+)\))", commit_field)
    if not match or not sha.startswith(match[2]) or (item["commit_link"] and match[3] != item["commit_link"]):
        failures.append("incorrect-commit-reference")
    elif not resolve_prefix(match[2], sha):
        failures.append("ambiguous-commit-reference")
    if item["version_changed"]:
        if heading != f"## 🔖 VERSION {item['version']}":
            failures.append("missing-or-incorrect-version-separator")
        previous = item["previous_version"] or "—"
        if f"**Changement de version : {previous} → {item['version']}**" not in lines:
            failures.append("incorrect-version-transition")
    elif heading.startswith("## 🔖 VERSION"):
        failures.append("unexpected-version-separator")
    elif rules.data["changelog"]["entry_format"] == "legacy":
        match = re.fullmatch(r"### (\S+) (\S.*)", heading)
        emoji = normalize_emoji(match[1]) if match else None
        known = {normalize_emoji(value) for value in rules.glyphs.values()}
        if emoji not in known or (item["emoji"] and emoji != normalize_emoji(item["emoji"])):
            failures.append("incorrect-entry-gitmoji")
    if rules.data["changelog"]["entry_format"] == "detailed":
        return failures + detailed_failures(lines, heading, item, rules)
    if not section_present(lines, CATEGORIES):
        failures.append("missing-changes")
    if not section_present(lines, ("Impact",)):
        failures.append("missing-impact")
    if item["breaking"] and not section_present(lines, ("Breaking", "Compatibility", "Compatibilité")):
        failures.append("missing-breaking-description")
    return failures


def markdown_slug(heading: str) -> str:
    heading = LINK.sub(lambda m: m[1], heading.lower())
    return "".join("-" if char == " " else char for char in heading
                   if char in "-_ " or unicodedata.category(char)[0] in "LMN")


def markdown_anchors(content: str) -> set[str]:
    anchors = set(re.findall(r'''<a\s+(?:id|name)=["']([^"']+)["']''', content, re.IGNORECASE))
    counts: dict[str, int] = {}
    fence = None
    previous = ""
    for line in content.splitlines():
        if match := re.match(r"^ {0,3}(\x60{3,}|~{3,})(.*)$", line):
            if fence is None:
                fence = match[1]
            elif match[1].startswith(fence) and not match[2].strip():
                fence = None
            previous = ""
            continue
        if fence:
            continue
        match = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        heading = match[1] if match else previous.strip() if re.fullmatch(r" {0,3}(?:=+|-+)\s*", line) else ""
        previous = line
        if heading:
            slug = markdown_slug(heading)
            counter = counts.get(slug, 0)
            anchor = slug if counter == 0 else f"{slug}-{counter}"
            while anchor in anchors:
                counter += 1
                anchor = f"{slug}-{counter}"
            counts[slug] = counter + 1
            anchors.add(anchor)
    return anchors


def project_reference_href(reference: str, changelog_path: str) -> str:
    parsed = urlsplit(reference)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return reference
    target = relpath(portable(unquote(parsed.path)), dirname(changelog_path) or ".")
    return (quote(target, safe="-._~/") + ("?" + parsed.query if parsed.query else "")
            + ("#" + parsed.fragment if parsed.fragment else ""))


def reference_checker(project: Project, changelog_path: str, content: str, at: str | None):
    @lru_cache(maxsize=None)
    def valid(destination: str, review_id: str | None = None) -> bool:
        try:
            parsed = urlsplit(destination)
            if parsed.scheme or parsed.netloc:
                return (parsed.scheme in {"http", "https"} and bool(parsed.hostname)
                        and not parsed.username and review_id is None)
            path = unquote(parsed.path)
            if "\\" in path or path.startswith("/") or "\0" in path:
                return False
            relative = normpath(join(dirname(changelog_path), path)) if path else changelog_path
            if relative != ".":
                relative = portable(relative)
            fragment = unquote(parsed.fragment)
            if relative == changelog_path:
                return review_id is None and (not fragment or fragment in markdown_anchors(content))
            if at:
                mode = output(project.root, "ls-tree", "-z", at, "--", ":(literal)" + relative).partition(" ")[0]
                if not fragment and review_id is None:
                    return relative == "." or mode in {"100644", "100755", "040000"}
                if mode not in {"100644", "100755"}:
                    return False
                target = snapshot(project.root, at, relative)
            else:
                local = project.root if relative == "." else project.path(relative)
                if not fragment and review_id is None:
                    return local.is_file() or local.is_dir()
                target = local.read_text(encoding="utf-8-sig") if local.is_file() else None
            if target is None or (fragment and fragment not in markdown_anchors(target)):
                return False
            if review_id:
                metadata = parse_markdown_metadata(target)
                return bool(metadata and metadata["type"] == "review" and metadata["id"] == review_id)
            return True
        except (Error, OSError, ValueError, UnicodeError):
            return False

    return valid


def reference_issues(lines: list[str], valid) -> list[str]:
    in_references = False
    empty = False
    failures = []
    for line in [*lines, "###"]:
        if line.startswith("#") or line == f"**{REFERENCE_SECTION}**":
            if in_references and empty:
                failures.append("empty-reference-section")
            in_references = line in REFERENCE_HEADINGS
            empty = in_references
        links = list(LINK.finditer(line))
        if in_references and line.strip() and not line.startswith(("#", "**")):
            empty = False
            if not links:
                failures.append("invalid-reference")
        for link in links:
            review = re.match(r"REV-[0-9]{3,}(?=\s|$)", link[1]) if in_references else None
            if not valid(link[2] or link[3], review[0] if review else None):
                failures.append("invalid-reference")
    return failures


def scan(project: Project, rules: Policy, *, at: str | None = None, before: str | None = None,
         legacy_view: bool = False, worktree: bool = False) -> dict:
    root = project.root
    require_full_history(root)
    head = revision(root, "HEAD", empty=True) if worktree else at
    sequence = [] if (worktree and head is None) or (at is None and empty_main(root, rules)) else history(root, rules, at=head)
    options = rules.data["changelog"]
    first = boundary(sequence, options["start_after"])
    window_start = boundary(sequence, before) if before is not None else first
    path = portable(options["path"])
    local = project.path(path)
    content = (snapshot(root, at, path) or "") if at else local.read_text(encoding="utf-8-sig") if local.is_file() else ""
    from . import changelog_archives, release_ledger as ledger, release_manager

    data = ledger.load(project, at)
    rendered = content
    redirects = {}
    read_version = lru_cache(maxsize=None)(lambda sha: version(root, rules, sha))
    if data is not None:
        index = ledger.positions(sequence)
        rendered = ledger.render_history(project, rules, data, index, read_version=read_version, at=at)
        previous = content
        content = ledger.projection(data, index)
        redirects = data.get("reference_redirects", {})
        metadata = release_manager.metadata_issues(project, rules, data, sequence, at=at,
                                                   release_checks=not data.get("timeline") or bool(data.get("roadmap_publications")),
                                                   rendered=rendered)
        projected = {path: rendered}
        if not at or snapshot_bytes(root, at, changelog_archives.INDEX) is not None:
            projected, _ = changelog_archives.render(project, rules, data, index, rendered,
                                                      read_version=read_version, at=at)
        if previous != projected[path]:
            blocks, view_issues = entries(previous)
            # Legacy renderers may use different section headings and omit END.
            same_legacy_markers = (legacy_view and at and previous.strip() and blocks.keys() == data["entries"].keys()
                                   and all(issue["code"] == "missing-end-marker" for issue in view_issues))
            same_legacy_signal = at and re.sub(r"(?m)^\*\*BREAKING CHANGE\*\*$", "💥 **BREAKING CHANGE**", previous) == projected[path]
            if not same_legacy_markers and not same_legacy_signal:
                metadata.append({"code": "generated-changelog-drift", "path": path})
        for name, expected in projected.items():
            if name == path:
                continue
            view = project.path(name)
            actual = snapshot(root, at, name) if at else view.read_text(encoding="utf-8-sig") if view.is_file() else None
            if actual != expected:
                metadata.append({"code": "generated-changelog-drift", "path": name})
    else:
        metadata = []
    existing, issues = entries(content.lstrip("\ufeff"))
    issues.extend(metadata)
    valid = reference_checker(project, path, rendered, at)

    def valid_reference(destination, review_id=None):
        return valid(redirects.get(destination, destination), review_id)

    def resolve_prefix(prefix, sha):
        objects = output(root, "rev-parse", f"--disambiguate={prefix}").splitlines()
        return objects == [sha]

    index = {sha: number for number, sha in enumerate(sequence)}
    last = len(sequence)
    for sha in existing:
        if sha not in index:
            exists = not query(root, "cat-file", "-e", f"{sha}^{{commit}}").returncode
            issues.append({"code": "sha-outside-first-parent" if exists else "sha-unavailable", "sha": sha})
        else:
            if index[sha] >= last:
                issues.append({"code": "out-of-order", "sha": sha})
            last = index[sha]
    missing, warnings, exempt, documented, transitions = [], [], [], [], []
    version_base = None
    # An adoption boundary can fall inside a version. Keep its real preceding bound.
    for i, sha in enumerate(sequence[:first]):
        current, state = read_version(sha)
        previous, previous_state = read_version(sequence[i - 1] if i else None)
        if i and state == "known" and previous_state != "unknown" and current != previous:
            version_base = sha
    for i, sha in enumerate(sequence[first:], first):
        item = details(project, rules, commit(root, sha), read_version=read_version)
        if item["invalid_technical_commit"]:
            issues.append({"code": "invalid-technical-commit", "sha": sha})
        if item["version_changed"]:
            item["version_range"] = {
                "after": version_base, "through": sha,
                "count": i + 1 - (index[version_base] + 1 if version_base else 0),
            }
            version_base = sha
            transitions.append(item)
        if item["version_uncertain"]:
            warnings.append({"code": "product-version-uncertain", "sha": sha})
        if item["maintenance_altered_history"]:
            prior = ledger.load(project, item["parents"][0])
            previous = ledger.projection(prior, index) if prior is not None else snapshot(root, item["parents"][0], path) or ""
            if data is not None:
                restored = ledger.preserves_adoption(previous, data, index)
                if prior is not None:
                    restored = restored and ledger.preserves_published(prior, data)
            else:
                restored = prior is None and preserves_log(previous, content)
            if not restored:
                issues.append({"code": "maintenance-altered-history", "sha": sha})
        if sha in existing:
            documented.append(item)
            record = data["entries"].get(sha, {}) if data else {}
            consolidation = record.get("consolidation")
            expected = item
            if consolidation is not None:
                base_url = consolidation.get("link_base")
                expected = item | {"commit_link": base_url + sha if base_url else None}
            failures = validate_entry(existing[sha], expected, rules, resolve_prefix=resolve_prefix)
            failures.extend(reference_issues(existing[sha], valid_reference))
            issues.extend({"code": code, "sha": sha} for code in failures)
        elif item["maintenance"] and not (data and data.get("timeline") and item["merge"]):
            exempt.append(sha)
        else:
            missing.append(item)
    current, state = read_version(sequence[-1] if sequence else None)
    if sequence and data and data.get("timeline") and state != "disabled":
        for spec in version_sources(rules.data):
            value, source_state = version(root, rules, sequence[-1], spec=spec)
            if source_state != "known" or value != current:
                issues.append({"code": "product-version-source-mismatch", "path": spec["path"]})
    return {
        "ok": not missing and not issues, "project": project.data["project"]["id"],
        "branch": query(root, "symbolic-ref", "--short", "-q", "HEAD").stdout.strip() if worktree else rules.data["main_branch"],
        "path": path, "version": current, "version_state": state, "start_after": options["start_after"],
        "schema_version": 1, "head": sequence[-1] if sequence else None, "structured": data is not None,
        "considered": len(sequence) - first, "integrated": sequence[window_start:], "missing": missing,
        "documented": documented, "exempt": exempt, "issues": issues, "warnings": warnings,
        "last_version_change": transitions[-1]["sha"] if transitions else version_base,
        "summary": {
            "expected": len(sequence) - first - len(exempt), "documented": len(documented),
            "missing": len(missing), "merges_documented": sum(item["merge"] for item in documented),
            "invalid_references": sum("reference" in issue["code"] for issue in issues),
            "duplicates": sum(issue["code"] == "duplicate-sha" for issue in issues),
            "missing_version_changes": sum(item["version_changed"] for item in missing)
            + len({issue["sha"] for issue in issues if issue["code"] in {
                "missing-or-incorrect-version-separator", "incorrect-version-transition", "missing-version-rule",
                "invalid-version-summary-size",
            }}),
        },
    }


def select_items(report: dict, *, review: bool, start: str | None = None, end: str | None = None,
                 version_target: str | None = None) -> list[dict]:
    sequence = report["integrated"]
    first = sequence.index(start) if start in sequence else 0
    last = sequence.index(end) + 1 if end in sequence else len(sequence)
    if (start and start not in sequence) or (end and end not in sequence) or (start and end and first >= last):
        raise Error("Select ordered first-parent commits within the covered history")
    items = report["documented"] if review else report["missing"]
    if version_target:
        transitions = [item for item in report["documented"] + report["missing"]
                       if item["version_changed"] and item["version"] == version_target]
        if len(transitions) != 1:
            raise Error("The selected version must identify one covered product-version transition")
        through = sequence.index(transitions[0]["sha"]) + 1
        first = max(first, through - transitions[0]["version_range"]["count"])
        last = min(last, through)
    selected = set(sequence[first:last])
    return [item for item in items if item["sha"] in selected]


def prompt(project: Project, rules: Policy, report: dict, limit: int | None = None, *,
           agent: str = "codex", review: bool = False, draft: bool = False, items: list[dict] | None = None) -> str:
    count = limit if limit is not None else rules.data["changelog"]["batch_size"]
    if not 1 <= count <= 100:
        raise Error("The prompt batch limit must be between 1 and 100")
    if items is None:
        items = report["documented"] if review else report["missing"]
    filename = "changelog-review" if review else "changelog"
    source = bundled(f".blueprint/prompts/{filename}.md").read_text(encoding="utf-8").strip()
    mapping = ", ".join(f"{kind} {'/'.join(rules.emoji(name) for name in names)}"
                        for kind, names in rules.data["types"].items())
    lines = [
        source, "", f"Agent {agent}. Projet {report['project']}, branche {report['branch']}, changelog {report['path']}.",
        f"Version du produit {report['version'] or 'indéterminée'} ({report['version_state']}).",
        f"Convention Gitmoji + Conventional Commits, langue {rules.data['language']}, "
        f"maximum {rules.data['max_subject']} caractères. Scope obligatoire {rules.data['scope_required']}.",
        f"Associations autorisées {mapping}.",
        f"Scopes configurés {', '.join(rules.data['scopes']) or 'libres'}. "
        f"Format des entrées {rules.data['changelog']['entry_format']}.",
        f"Lot de {min(count, len(items))} sur {len(items)} commits sélectionnés, du plus ancien au plus récent.", "",
        "Chercher les éléments pertinents sans importer leur contenu dans ce prompt.",
        f"- Documentation et rapports sous {project.logical('documentation')}/.",
        "- Repérer les références candidates avec blueprint doc search ou blueprint doc context --tag. "
        "Vérifier chaque référence dans le diff ou les preuves du changement avant de la citer.",
        f"- Roadmap {rules.data['release']['roadmap'] or 'à rechercher parmi les documents de conception'}.",
        "- Définitions, demandes et preuves rattachées à la roadmap documentaire.",
        "- Instructions distribuées dans .blueprint/instructions/git/changelog.md.", "",
    ]
    if draft:
        lines.extend(["# Brouillon de travail", "", "Les éléments à rédiger doivent être complétés après lecture des diffs.", ""])
    for item in items[:count]:
        lines.extend([
            f"## {item['sha']}", f"Date Git {item['date']}. Merge {'oui' if item['merge'] else 'non'}.",
            "Parents " + (", ".join(item["parents"]) or "aucun") + ".",
            f"Type {item['type'] or 'indéterminé'}. Rupture {'oui' if item['breaking'] else 'non'}.",
        ])
        if item["commit_link"]:
            lines.append(f"Lien {item['commit_link']}")
        if item["version_changed"]:
            lines.append(f"Version {item['previous_version'] or '—'} → {item['version']}.")
            bounds = item["version_range"]
            range_arg = f"{bounds['after']}..{bounds['through']}" if bounds["after"] else bounds["through"]
            lines.append(f"Période de version ({bounds['count']} commits) à examiner avec "
                         f"\x60git log --first-parent --reverse {range_arg}\x60.")
        if item["version_uncertain"]:
            lines.append("Version indéterminée dans au moins un arbre Git.")
        lines.extend(["", "\x60\x60\x60shell", *item["commands"], "\x60\x60\x60", ""])
        if draft:
            if item["version_changed"]:
                separator = (f"---\n\n## 🔖 VERSION {item['version']}\n\n"
                             f"**Changement de version : {item['previous_version'] or '—'} → {item['version']}**")
                summary = ["", "### Résumé de la version", "", "- <gitmoji> <type>(<scope>): <Changement sur la période>"]
            else:
                separator = "### <gitmoji> <type>(<scope>): <titre>"
                summary = []
            reference = f"\x60{item['sha'][:12]}\x60"
            if item["commit_link"]:
                reference = f"[{reference}]({item['commit_link']})"
            lines.extend(["\x60\x60\x60markdown", f"<!-- blueprint:commit {item['sha']} -->", separator, "",
                          f"Date : {item['date']}", f"Commit : {reference}", "",
                          "#### Résumé", "", "<Résumé vérifié>", "", "#### <gitmoji> <catégorie>", "",
                          "- <gitmoji> <type>(<scope>): <Modification détaillée>", *summary, "\x60\x60\x60", ""])
    return "\n".join(lines) + "\n"
