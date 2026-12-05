"""Derived major-generation views of the canonical continuous changelog."""

from urllib.parse import unquote

from . import changelog, changelog_redirects, changelog_references, document_links, release_ledger, versions
from .core import Error, json_text, read_json
from .distribution import current_bytes

INDEX = "changelog/index.json"


def archive(major):
    return f"changelog/CHANGELOG-V{major}.md"


def render(project, rules, data, positions, combined, *, read_version=None, at=None):
    main = rules.data["changelog"]["path"]
    if not data.get("timeline"):
        return {main: combined}, {}
    lookup = read_version or (lambda sha: changelog.version(project.root, rules, sha))
    navigation = release_ledger.version_navigation(data, positions, lookup)
    versions_at, periods = navigation
    head = next(reversed(positions), None)
    current = versions_at.get(head)
    if current is None:
        return {main: combined}, {}
    major = versions.require(current["value"]).major
    majors = {p["number"]: versions.require(p["value"]).major for p in periods}
    if len(set(majors.values())) == 1:
        return {main: combined}, {}
    if max(majors.values()) > major:
        raise Error("Cannot reassign archived generations after a decrease in the declared major version")
    if data.get("native_navigation"):
        release_ledger.native_navigation(data, periods)
    files = {i: main if i == major else archive(i) for i in sorted(set(majors.values()))}
    locations = {}
    rows = []
    for period in periods:
        path = files[majors[period["number"]]]
        anchor = period["anchor"]
        aliases = [period["legacy_anchor"]] if "legacy_anchor" in period else []
        locations.update((key, path) for key in [anchor, *aliases])
        version_id = period["value"]
        record = data["versions"].get(version_id, {})
        rows.append({"version": version_id, "file": path, "anchor": anchor, "aliases": aliases,
                     "status": record.get("status", "declared")})
    redirects = changelog_redirects.verified(project, main, combined, data.get("reference_redirects", {}), at)
    resolver = changelog_references.Resolver(project, main, combined, at)
    views = {}
    for generation, path in files.items():
        source = release_ledger.render_history_source(project, rules, data, positions, generation=generation,
                                                       navigation=navigation)
        text = changelog_references.apply_display(source, data.get("reference_display", {}), redirects)
        text = changelog_references.refresh_labels(text, resolver)
        local_anchors = changelog.markdown_anchors(text)

        def resolve(target, suffix):
            fragment = unquote(suffix.partition("#")[2])
            if target == main and fragment:
                return locations.get(fragment, path if fragment in local_anchors else main), suffix
            return target, suffix

        views[path] = document_links.relocate_markdown(text, main, path, resolve)
    views[INDEX] = json_text({"schema_version": 1, "current_version": current["value"], "current_major": major,
                              "generations": {str(i): {"file": p, "archived": i != major} for i, p in files.items()},
                              "versions": rows})
    return views, locations


def pending(project, main, views, locations, *, relocate_links=True, rescan_links=False):
    paths = {main, *views}
    old_archives = set()
    if project.path(INDEX).is_file():
        manifest = read_json(project.path(INDEX))
        try:
            old_archives = {archive(int(key)) for key, row in manifest["generations"].items()
                            if row["archived"] and row["file"] == archive(int(key))}
        except (KeyError, TypeError, ValueError):
            raise Error("Invalid changelog generation index") from None
        if old_archives - views.keys():
            raise Error("Existing changelog archives are not in the derived layout; review before rewriting")
        paths.update(old_archives)
    changes = {}
    for path, text in views.items():
        before = current_bytes(project, path)
        if before is None or before.decode("utf-8-sig").replace("\r\n", "\n") != text:
            if path not in {main, INDEX} and before is not None and path not in old_archives:
                raise Error(f"Archive already exists outside the generated layout: {path}")
            changes[path] = before, text.encode("utf-8")
    if not relocate_links or not locations or not (changes or rescan_links):
        return changes
    for name in sorted(document_links.discover(project) - paths):
        if not name.casefold().endswith((".md", ".markdown")):
            continue
        path = document_links.reference_paths.current_path(project, name)
        if path is None or not path.is_file():
            continue
        before = path.read_bytes()
        text = document_links.load_text(before)
        if text is None or document_links.protected(name, text, paths):
            continue

        def resolve(target, suffix):
            if target not in paths:
                return None
            fragment = unquote(suffix.partition("#")[2])
            return (locations[fragment], suffix) if fragment in locations else None

        updated = document_links.relocate_markdown(text, name, name, resolve)
        if text != updated:
            encoding = "utf-8-sig" if before.startswith(b"\xef\xbb\xbf") else "utf-8"
            changes[name] = before, updated.encode(encoding)
    return changes
