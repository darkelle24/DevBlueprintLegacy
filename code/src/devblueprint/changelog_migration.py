"""Migrate reference blocks without rewriting release or merge evidence."""

from contextlib import nullcontext
from difflib import unified_diff
from urllib.parse import quote

from . import changelog, changelog_archives, changelog_redirects, changelog_references as refs, document_links
from . import release_ledger as ledger, release_manager
from .core import Error, atomic_write
from .distribution import current_bytes


def relocated_views(project, rules, moves):
    """Keep ledger entries intact while updating the destinations of live views."""
    data = ledger.load(project)
    if data is None:
        return {}
    source = ledger.source_path(project)
    path = rules.data["changelog"]["path"]
    index = ledger.positions(release_manager.sequence(project, rules, worktree=True))
    redirects = dict(data.get("reference_redirects", {}))

    def destination(href):
        parsed = document_links.local_reference(href, path)
        if parsed and parsed[0] in moves:
            return document_links.relative_reference(path, moves[parsed[0]], parsed[1])
        return None

    for href, target in list(redirects.items()):
        if updated := destination(target):
            redirects[href] = updated

    def visit(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key != "reference_redirects":
                    visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)
        elif isinstance(value, str):
            if value in moves:
                href = changelog.project_reference_href(quote(value, safe="/"), path)
                redirects[href] = destination(href)
            for link in document_links.markdown_references(value):
                if updated := destination(link.value):
                    redirects[link.value] = updated

    if moves:
        visit(data)
        for link in document_links.markdown_references(ledger.render_history_source(project, rules, data, index)):
            if updated := destination(link.value):
                redirects[link.value] = updated
    after = data | {"reference_redirects": redirects} if redirects != data.get("reference_redirects", {}) else data
    ledger.validate(after)
    rendered = ledger.render_history(project, rules, after, index)
    views, locations = changelog_archives.render(project, rules, after, index, rendered)
    pending = changelog_archives.pending(project, path, views, locations, rescan_links=True)
    if after != data:
        pending[source] = current_bytes(project, source), ledger.serialize(after).encode("utf-8")
    return pending


def plan(text, resolver, replacements, *, path, report, details=False, installed=(), redirects=None, imports=None):
    for start, _, sha, body in refs.blocks(text):
        report["blocks_checked"] += 1
        fingerprint = refs.fingerprint(body)
        if fingerprint in installed:
            continue  # Installed display overrides already carry their own provenance.
        links, issues = [], []
        seen, pending = set(), {}
        for line in body:
            if not line.strip() or line in refs.GROUPS or line in refs.LEGACY_GROUPS:
                continue
            if line in seen:
                continue
            seen.add(line)
            try:
                if imports:
                    _, angled, plain = refs.link_parts(line)
                    href = angled or plain
                    if not resolver.valid(href):
                        if target := redirects.get(href) or imports.resolve(href):
                            pending[href] = target
                            line = refs.redirect_link(line, pending)
                links.append(refs.read_link(line, resolver))
            except (ValueError, Error) as exc:
                issues.append({"code": str(exc) if isinstance(exc, ValueError) else "unsupported-reference",
                               **({"line_text": line} if details else {})})
        if not links and not issues:
            issues.append({"code": "empty-reference-section"})
        rendered = refs.render(links)
        link_lines = [line for line in rendered if line.startswith("- ")]
        if len(set(link_lines)) != len(links):
            issues.append({"code": "ambiguous-reference"})
        if issues:
            report["exceptions"].append({"path": path, "line": start + 1, **({"commit": sha} if sha else {}),
                                         "issues": issues})
            continue
        if pending:
            redirects.update(pending)
        if rendered != body:
            replacements[fingerprint] = "\n".join(rendered)
            report["blocks_changed"] += 1
            report["references_migrated"] += len(links)
            report["duplicates_removed"] += sum(line in seen for line in body) - len(links)


def normalize_references(project, rules, *, apply=False, details=False, full=False):
    path = rules.data["changelog"]["path"]
    target = project.path(path)
    with project.project_lock() if apply else nullcontext():
        original = target.read_bytes()
        text = original.decode("utf-8")
        source_text = text
        before = ledger.load(project)
        existing = {} if before is None else before.get("reference_display", {})
        old_redirects = {} if before is None else before.get("reference_redirects", {})
        redirects = dict(old_redirects)
        replacements = dict(existing)
        if before is not None:
            shas = release_manager.sequence(project, rules, worktree=True)
            index = ledger.positions(shas)
            baseline = ledger.render_history(project, rules, before, index)
            installed_view = baseline
            if project.path(changelog_archives.INDEX).is_file():
                views, _ = changelog_archives.render(project, rules, before, index, baseline)
                installed_view = views[path]
            if installed_view != text.removeprefix("\ufeff").replace("\r\n", "\n"):
                raise Error("The generated changelog differs from the release ledger. Reconcile it before migrating references.")
            text = baseline
            source_text = ledger.render_history_source(project, rules, before, index)

        report = {"ok": True, "dry_run": not apply, "changed": False, "path": path,
                  "blocks_checked": 0, "blocks_changed": 0, "references_migrated": 0,
                  "duplicates_removed": 0, "exceptions": []}
        resolver = refs.Resolver(project, path, text.removeprefix("\ufeff"))
        imports = changelog_redirects.Imports(resolver) if full else None
        installed = existing.keys()
        plan(source_text, resolver, replacements, path=path, report=report, details=details, installed=installed,
             redirects=redirects, imports=imports)
        if before is not None:
            # The render can hide original commits incorporated through a merge.
            visible = {match[1] for line in text.splitlines() if (match := changelog.MARKER.fullmatch(line))}
            for sha, entry in before["entries"].items():
                if sha in visible:
                    continue
                source = f"<!-- blueprint:commit {sha} -->\n" + entry["markdown"]
                plan(source, resolver, replacements,
                     path=ledger.source_path(project), report=report, details=details, installed=installed,
                     redirects=redirects, imports=imports)

        rendered = refs.apply_display(source_text, replacements, redirects)
        if before is not None:
            rendered = refs.refresh_labels(rendered, resolver)
        if full:
            report["redirects_added"] = len(redirects.keys() - old_redirects.keys())
        after = before
        if before is not None:
            if replacements != existing:
                after = after | {"reference_display": replacements}
            if redirects != old_redirects:
                after = after | {"reference_redirects": redirects}
            if full:
                added, issues = release_manager.historical_roadmap(project, rules, before, shas)
                report.update(versions_enriched=len(added), association_issues=issues,
                              navigation_changed=not before.get("native_navigation", False))
                after = after | {"native_navigation": True}
                if added:
                    after = after | {"roadmap_publications": before.get("roadmap_publications", {}) | added}
            ledger.validate(after)
            expected = ledger.render_history(project, rules, after, index)
            if full and (report["navigation_changed"] or report["versions_enriched"]):
                rendered = expected
            elif expected != rendered.removeprefix("\ufeff").replace("\r\n", "\n"):
                raise Error("Normalization would diverge from the generated changelog")
        elif full:
            report["navigation_changed"] = False
            report["exceptions"].append({"path": path, "issues": [{"code": "no-release-ledger"}]})
        report["would_change"] = rendered != text or after != before
        if details:
            report["diff"] = "\n".join(unified_diff(text.splitlines(), rendered.splitlines(),
                                                     fromfile=path, tofile=path, n=0, lineterm=""))
        if apply and report["would_change"]:
            if target.read_bytes() != original:
                raise Error("The changelog changed during migration; retry")
            if before is None:
                atomic_write(target, rendered)
            else:
                if release_manager.sequence(project, rules, worktree=True) != shas:
                    raise Error("Git history changed during migration; retry")
                report["changed"] = release_manager.write_views(project, rules, before, after, rendered, positions=index)
                return report
            report["changed"] = True
        return report
