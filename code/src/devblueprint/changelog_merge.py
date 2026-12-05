"""Deterministic changelog consolidation, without modifying Git refs."""

import re
from contextlib import nullcontext
from copy import deepcopy
from hashlib import sha256

from . import changelog, changelog_references, git_standard as git, release_ledger as ledger, release_manager
from .core import Error


def branch_ref(root, name):
    ref = f"refs/heads/{name}"
    if git.query(root, "check-ref-format", ref).returncode:
        raise Error("Invalid local branch name")
    return git.revision(root, ref)


def sections(markdown):
    """Read only the existing detailed contract; never infer semantic categories."""
    result = {}
    current = None
    fence = None
    for line in markdown.splitlines():
        if token := re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line):
            value, suffix = token.groups()
            if fence is None:
                fence = value
            elif value.startswith(fence) and not suffix.strip():
                fence = None
            if current is not None:
                result[current].append(line)
            continue
        if fence is None and (header := re.match(r"^(#{2,4}) (.+)$", line)):
            level, title = header.groups()
            current = title if level == "####" or title == "Résumé de la version" else None
            if current is not None:
                result.setdefault(current, [])
        elif current is not None:
            result[current].append(line)
    return {name: "\n".join(lines).strip("\n") for name, lines in result.items()}


def rows(body):
    parts = []
    for line in body.splitlines():
        if line.startswith(("- ", "* ", "+ ")):
            parts.append(line[2:])
        elif line.startswith("  ") and parts:
            parts[-1] += "\n" + line
    return parts


def reference(root, sha):
    label = f"`{sha[:12]}`"
    return f"[{label}]({url})" if (url := changelog.commit_link(root, sha)) else label


def entry_issues(project, rules, item, details, tip):
    root = project.root
    blocks, issues = changelog.entries(f"<!-- blueprint:commit {details['sha']} -->\n{item['markdown'].rstrip()}\n{changelog.END}\n")
    lines = blocks.get(details["sha"], [])
    valid_ref = changelog.reference_checker(project, rules.data["changelog"]["path"], item["markdown"], tip)
    return [issue["code"] for issue in issues] + changelog.validate_entry(
        lines, details, rules, resolve_prefix=lambda prefix, oid: git.output(
            root, "rev-parse", f"--disambiguate={prefix}").splitlines() == [oid]
    ) + changelog.reference_issues(lines, valid_ref)


def collect(project, rules, target, parents):
    root = project.root
    commits = git.output(root, "rev-list", "--topo-order", *parents, "^" + target).splitlines()
    known, tips = {}, {}
    for parent in parents:
        source = ledger.load(project, parent) or {"entries": {}}
        for sha in git.output(root, "rev-list", parent, "^" + target).splitlines():
            if sha not in source["entries"]:
                continue
            item = source["entries"][sha]
            if sha in known and known[sha] != item:
                raise Error(f"Conflicting source entries for {sha}")
            known[sha], tips[sha] = item, parent
    missing, issues, summaries, context, references, grouped, duplicates = [], [], [], [], {}, {}, 0
    warnings = []
    for sha in commits:
        commit = git.commit(root, sha)
        details = changelog.details(project, rules, commit)
        item = known.get(sha)
        if item is None:
            if not details["maintenance"]:
                missing.append(sha)
            continue
        failures = entry_issues(project, rules, item, details, tips[sha])
        if failures:
            issues.extend({"code": code, "sha": sha} for code in failures)
            continue
        if item.get("consolidation"):
            # Nested merges contribute their original entries, not generated duplicates.
            continue
        if details["type"] == "revert":
            warnings.append({"code": "revert-retained", "sha": sha})
        parsed = sections(item["markdown"])
        if summary := parsed.get("Résumé"):
            summaries.append({"sha": sha, "text": summary})
        refs = list(dict.fromkeys([*rows(parsed.get(changelog.REFERENCE_SECTION, "")), *item.get("references", [])]))
        for ref in refs:
            references.setdefault(ref, []).append(sha)
        if compatibility := parsed.get("Compatibilité et migration") or parsed.get("Breaking") or parsed.get("Compatibility"):
            context.append({"sha": sha, "text": compatibility})
        if disclosures := ledger.disclosure_lines(item):
            context.append({"sha": sha, "text": "\n".join(disclosures).strip()})
        if details["version_changed"]:
            context.append({"sha": sha, "version": details["version"], "text": parsed.get("Résumé de la version", "")})
        found = False
        for category, body in parsed.items():
            if category in {"Résumé", "Résumé de la version", changelog.REFERENCE_SECTION,
                            "Compatibilité et migration", "Breaking", "Compatibility"}:
                continue
            for line in rows(body):
                qualifications, description = changelog.qualified_changes(line)
                if not qualifications:
                    continue
                found = True
                key = (category, line)
                if key in grouped:
                    duplicates += 1
                row = grouped.setdefault(key, {"id": sha256(f"{category}\n{line}".encode()).hexdigest(),
                                               "category": category, "line": line, "description": description,
                                               "qualifications": [{"emoji": emoji, "type": kind,
                                                                   "scopes": [part.strip() for part in (scope or "").split(",") if part.strip()],
                                                                   "breaking": bool(bang)}
                                                                  for emoji, kind, scope, bang in qualifications],
                                               "origins": [], "references": []})
                if sha not in row["origins"]:
                    row["origins"].append(sha)
                row["references"] = list(dict.fromkeys([*row["references"], *refs]))
        if not found:
            issues.append({"code": "missing-structured-source-changes", "sha": sha})
    return {"ok": not missing and not issues, "missing": missing, "issues": issues, "commits": commits,
            "duplicate_lines": duplicates, "changes": list(grouped.values()), "summaries": summaries,
            "context": context, "references": references, "warnings": warnings}, known


def merge_entry(project, rules, item, report, *, link_base, legacy_references=False):
    root = project.root
    details = changelog.details(project, rules, item)
    title = item.message.splitlines()[0] if item.message else "Intégrer les changements documentés"

    def link(sha):
        label = f"`{sha[:12]}`"
        return f"[{label}]({link_base}{sha})" if link_base else label
    parsed = git.committed_message(root, rules, item)
    if not changelog.editorial_qualifications(title, rules, multiple=False, breaking=details["breaking"]):
        scope = parsed.get("scope") or next(iter(rules.data["scopes"]), "integration")
        title = f"{rules.emoji('twisted-rightwards-arrows')} merge({scope}): {title}"
    rows_by_category = {}
    for row in report["changes"]:
        rows_by_category.setdefault(row["category"], []).append(row)
    if not rows_by_category:
        raise Error("No structured source changes are available; document this merge explicitly")
    lines = [f"### {title}"]
    if details["version_changed"]:
        after = details["version"]
        before = details["previous_version"] or "—"
        matching = [block for block in report["context"] if block.get("version") == after]
        if not matching or not 1 <= len(rows(matching[0]["text"])) <= 5:
            raise Error("The integrated version needs a documented summary of one to five lines")
        lines = ["---", "", f"## 🔖 VERSION {after}", "", f"**Changement de version : {before} → {after}**"]
    raw = git.output(root, "diff", "--no-ext-diff", "--no-textconv", "--numstat", "--no-renames", "-z",
                     item.parents[0], item.sha, "--")
    stats = [line.split("\t", 2) for line in raw.split("\0") if line]
    additions = sum(int(a) for a, _, _ in stats if a.isdigit())
    deletions = sum(int(d) for _, d, _ in stats if d.isdigit())
    lines += ["", f"Date : {item.date}", f"Commit : {link(item.sha)}",
              f"Commits intégrés : {len(report['commits'])}", f"Fichiers modifiés : {len(stats)}",
              f"Lignes texte : +{additions} / -{deletions}"]
    if details["version_changed"]:
        lines += ["", f"Intégration : {title}", "", "### Résumé de la version", "", matching[0]["text"]]
    lines += ["", "#### Résumé", "", "Consolidation des entrées des commits intégrés."]
    for summary in report["summaries"]:
        lines += ["", f"{link(summary['sha'])} :", "", *[f"> {line}" for line in summary["text"].splitlines()]]
    if report["warnings"]:
        lines += ["", "Les annulations sont conservées ; leur effet net n’est pas inféré."]
    for category, changes in rows_by_category.items():
        lines += ["", f"#### {category}", ""]
        for row in changes:
            origins = ", ".join(link(sha) for sha in row["origins"])
            lines += [f"- {row['line']}", f"  · {origins}"]
    compatibility = [block for block in report["context"] if "version" not in block]
    breaking = details["breaking"] or any(qual["breaking"] for row in report["changes"] for qual in row["qualifications"])
    if compatibility or breaking:
        lines += ["", "#### Compatibilité et migration", "", "**BREAKING CHANGE**" if breaking else "Détails d’origine :"]
        for context in compatibility:
            lines += ["", link(context["sha"]), "", *[f"> {line}" for line in context["text"].splitlines()]]
    if report["references"]:
        refs = merge_references(project, rules, item, report["references"], legacy_references)
        lines += ["", f"#### {changelog.REFERENCE_SECTION}", "", *refs]
    return {"markdown": "\n".join(lines).rstrip() + "\n", "commits": report["commits"],
            "consolidation": {"changes": report["changes"], **({"link_base": link_base} if link_base else {})}}


def merge_references(project, rules, item, references, legacy):
    path = rules.data["changelog"]["path"]
    if legacy:
        return [
            f"- {ref}" if changelog.LINK.search(ref) else
            f"- [Référence {i}](<{changelog.project_reference_href(ref, path)}>)"
            for i, ref in enumerate(references, 1)
        ]
    content = changelog.snapshot(project.root, item.sha, path) or ""
    resolver = changelog_references.Resolver(project, path, content, at=item.sha)
    links, annotated = {}, []
    try:
        for value in references:
            if changelog.LINK.search(value) and not changelog.LINK.fullmatch(value):
                annotated.append(f"- {value}")
                continue
            link = (changelog_references.read_link(f"- {value}", resolver) if changelog.LINK.fullmatch(value)
                    else resolver.from_path(value))
            names = links.setdefault(link.reference.destination, {})
            names.setdefault(link.label, link)
    except ValueError:
        raise Error("An integrated reference needs review") from None
    for names in links.values():
        if len(names) > 1:
            names.pop(None, None)
    return changelog_references.render(
        (link for names in links.values() for link in names.values()), annotated=annotated
    )


def existing_merge_entry(project, rules, item, report, link_base, existing):
    if existing is not None and existing == merge_entry(project, rules, item, report,
                                                        link_base=link_base, legacy_references=True):
        return existing
    rendered = merge_entry(project, rules, item, report, link_base=link_base)
    if existing is not None and (existing | {"markdown": rendered["markdown"]}) == rendered:
        signature = changelog_references.presentation_signature
        path = rules.data["changelog"]["path"]
        resolver = changelog_references.Resolver(project, path, "", at=item.sha)
        verified = changelog_references.refresh_labels(existing["markdown"], resolver)
        if signature(verified) == signature(rendered["markdown"]):
            return existing
    return rendered


def provenance_matches(project, rules, sha, entry, entries):
    item = git.commit(project.root, sha)
    if len(item.parents) < 2 or merge_content_differences(project, rules, item):
        return False
    base, *parents = item.parents
    report, original = collect(project, rules, base, parents)
    if not report["ok"] or any(entries.get(oid) != row for oid, row in original.items()):
        return False
    try:
        return existing_merge_entry(project, rules, item, report, entry["consolidation"].get("link_base"), entry) == entry
    except Error:
        return False


def preserves_target(base, current):
    if not ledger.preserves_published(base, current):
        return False
    if any(current.get(key) != base.get(key) for key in ("prefix", "legacy_archive", "editorial_cycles")):
        return False
    for key in ("versions", "changes", "reference_display"):
        if any(current.get(key, {}).get(name) != item for name, item in base.get(key, {}).items()):
            return False
    return (base.get("target", current.get("target")) == current.get("target")
            and all(item in current.get("deployments", {}).get(version, [])
                    for version, items in base.get("deployments", {}).items() for item in items))


def merge_content_differences(project, rules, item):
    root = project.root
    target, *parents = item.parents
    managed = {path.encode() for path in (ledger.source_path(project), rules.data["changelog"]["path"])}

    def diff_paths(left, right):
        result = git.query(root, "diff", "--name-only", "--no-renames", "--no-ext-diff", "--no-textconv",
                           "--ignore-submodules=none", "-z", left, right, "--", binary=True)
        if result.returncode:
            raise Error("Could not verify the merge tree against its parents")
        return set(result.stdout.split(b"\0")) - {b""} - managed

    # A changed source path must have arrived unchanged (blob, mode or deletion).
    # If both branches affect a file and Git combines them, request review rather
    # than claiming that the source descriptions alone explain the resulting file.
    unexplained, sourced = set(), set()
    for parent in parents:
        ancestor = git.output(root, "merge-base", target, parent).strip()
        introduced = diff_paths(ancestor, parent)
        sourced.update(introduced)
        unexplained.update(introduced & diff_paths(parent, item.sha))
    unexplained.update(diff_paths(target, item.sha) - sourced)
    return [path.decode("utf-8", errors="replace") for path in sorted(unexplained)]


def consolidate(project, rules, *, source=None, target=None, commit=None, apply=False, relocate_links=True):
    root = project.root
    git.require_full_history(root)
    if commit and (source or target) or not commit and (not source or not target or apply):
        raise Error("Preview with --source and --target, or use --commit for a real merge; --apply requires --commit")
    with (project.project_lock() if apply else nullcontext(),
          git.worktree_index_lock(root) if apply else nullcontext()):
        if apply and git.output(root, "ls-files", "--unmerged"):
            raise Error("Resolve and commit the Git merge before applying changelog consolidation")
        item = None
        if commit:
            try:
                sha = git.revision(root, commit)
            except Error:
                return {"ok": False, "issues": [{"code": "commit-unavailable", "field": "commit"}]}
            item = git.commit(root, sha)
            if len(item.parents) < 2:
                raise Error("This commit has no merge parents; document rewritten or fast-forward commits individually")
            base, *parents = item.parents
        else:
            base, parents = branch_ref(root, target), [branch_ref(root, source)]
        data = ledger.load(project, base)
        if not data or not data.get("timeline"):
            raise Error("The target must adopt the continuous changelog before consolidation")
        report, original = collect(project, rules, base, parents)
        report |= {"target_commit": base, "source_commits": parents, "merge_commit": item.sha if item else None,
                   "dry_run": not apply, "changed": False}
        if not report["ok"] or item is None:
            return report
        if paths := merge_content_differences(project, rules, item):
            return report | {"ok": False, "issues": [{"code": "merge-content-needs-review", "paths": paths}]}
        shas = release_manager.sequence(project, rules, worktree=True)
        if item.sha not in shas:
            raise Error("Select a merge on the checked-out branch's first-parent history")
        before = release_manager.require_ledger(project)
        result = deepcopy(before)
        if not result.get("timeline") or not preserves_target(data, result):
            raise Error("The current ledger does not preserve the target's release data")
        existing = before["entries"].get(item.sha, {}).get("consolidation")
        url = changelog.commit_link(root, item.sha)
        link_base = existing.get("link_base") if existing is not None else url.removesuffix(item.sha) if url else None
        merged = existing_merge_entry(project, rules, item, report, link_base, before["entries"].get(item.sha))
        details = changelog.details(project, rules, item)
        failures = entry_issues(project, rules, merged, details, shas[-1])
        if failures:
            return report | {"ok": False, "issues": [{"code": code, "sha": item.sha} for code in failures]}
        for oid, row in (data["entries"] | original | {item.sha: merged}).items():
            if oid in result["entries"] and result["entries"][oid] != row:
                raise Error(f"The current ledger already contains a different entry for {oid}")
            result["entries"][oid] = row
        ledger.validate(result)
        from . import changelog_archives

        index = ledger.positions(shas)
        text = ledger.render_history(project, rules, result, index)
        views, locations = changelog_archives.render(project, rules, result, index, text)
        path = rules.data["changelog"]["path"]
        pending = changelog_archives.pending(project, path, views, locations, relocate_links=relocate_links)
        would_change = result != before or bool(pending)
        if apply:
            if release_manager.sequence(project, rules, worktree=True) != shas:
                raise Error("The target changed during consolidation; retry")
            report["changed"] = release_manager.write_views(project, rules, before, result, text, positions=index,
                                                            relocate_links=relocate_links)
        return report | {"entry": merged, "would_change": would_change, "markdown": views[path] if not apply else None}
