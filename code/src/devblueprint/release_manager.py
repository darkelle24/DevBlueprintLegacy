"""Version catalog, release analysis and checks over the existing Git standard."""

from __future__ import annotations

import re
from contextlib import nullcontext, redirect_stderr
from copy import deepcopy
from io import StringIO
from shlex import split
from urllib.parse import unquote

from . import audit, changelog, changelog_redirects, changelog_references, git_standard as git, modules, release_ledger as ledger, release_roadmap, versions
from .core import Error, Project, portable, read_json


DATED_CHANGE = re.compile(r"\d{4}-\d{2}-\d{2}-([a-z0-9]+(?:-[a-z0-9]+)*)\Z")


def sequence(project: Project, rules: git.Policy, *, at: str | None = None, worktree: bool = False) -> list[str]:
    if worktree:
        at = git.revision(project.root, "HEAD", empty=True)
        if at is None:
            return []
    return [] if at is None and git.empty_main(project.root, rules) else git.history(project.root, rules, at=at)


def tags(project: Project, rules: git.Policy, shas: list[str]) -> list[dict]:
    prefix = rules.data["release"]["tag_prefix"]
    index = ledger.positions(shas)
    result = []
    for tag in git.output(project.root, "tag", "--list").splitlines():
        if not tag.startswith(prefix) or not versions.parse(value := tag[len(prefix):]):
            continue
        ref = git.query(project.root, "rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}")
        sha = ref.stdout.strip() if ref.returncode == 0 else None
        product = changelog.version(project.root, rules, sha)[0] if sha in index else None
        result.append({"version": value, "tag": tag, "commit": sha, "on_main": sha in index,
                       "version_matches": product == value, "prerelease": bool(versions.require(value).prerelease)})
    return sorted(result, key=lambda item: (versions.require(item["version"]), item["tag"]), reverse=True)


def publication_evidence(data: dict, shas: list[str], tags: list[dict]) -> tuple[dict, list[str]]:
    index = ledger.positions(shas)
    ordered, invalid = ledger.publication_boundaries(data, index)
    by_tag = {row["tag"]: row for row in tags if row["on_main"] and row["version_matches"]}
    verified = {}
    last_tag = -1
    for value, item in ordered.items():
        tag = by_tag.get(item["tag"])
        if (tag and tag["version"] == value and tag["commit"] == item["commit"]
                and index[item["commit"]] >= index[item["through"]] and index[item["commit"]] > last_tag):
            verified[value] = item
            last_tag = index[item["commit"]]
        else:
            invalid.append(value)
    return verified, invalid


def published_records(project: Project, rules: git.Policy, shas: list[str], *, records=None) -> dict:
    if not shas:
        return {}
    committed = ledger.load(project, shas[-1])
    if not committed:
        return {}
    available = tags(project, rules, shas) if records is None else records
    verified, _ = publication_evidence(committed, shas, available)
    invalid = {row["version"] for row in lifecycle_issues(project, rules, committed, shas, records=available)
               if row["code"].startswith("publication-")}
    return {value: item for value, item in verified.items() if value not in invalid}


def inventory(project: Project, rules: git.Policy, *, prereleases: bool = False) -> dict:
    shas = sequence(project, rules)
    records = tags(project, rules, shas)
    data = ledger.load(project) or {"versions": {}}
    stable = next((row["version"] for row in records
                   if row["on_main"] and row["version_matches"] and not row["prerelease"]), None)
    published = published_records(project, rules, shas, records=records)
    recorded = {value for value, item in data["versions"].items() if item["status"] == "published"}
    ordered = sorted(published, key=versions.require, reverse=True)
    issues = lifecycle_issues(project, rules, data, shas, records=records)
    return {
        "ok": True,
        "declared": changelog.version(project.root, rules, shas[-1] if shas else None)[0],
        "target": data.get("target"),
        "candidates": {value: {"status": item["status"], "through": item.get("through")}
                       for value, item in data["versions"].items() if item["status"] in {"planned", "in-development"}},
        "deployments": data.get("deployments", {}),
        "latest_published": next(iter(ordered), None),
        "latest_stable_published": next((v for v in ordered if not versions.require(v).prerelease), None),
        "tagged_without_publication": [row["version"] for row in records
                                       if row["version_matches"] and row["version"] not in published],
        "issues": issues,
        "latest_stable_tagged": stable,
        "tagged": [row for row in records if prereleases or not row["prerelease"]],
        "published": sorted((v for v in published if prereleases or not versions.require(v).prerelease),
                            key=versions.require, reverse=True),
        "unverified_publication_records": sorted(recorded - published.keys(), key=versions.require, reverse=True),
        "historical": sorted((v for v, item in data["versions"].items() if item["status"] == "historical"),
                             key=versions.require, reverse=True),
    }


def lifecycle_issues(project: Project, rules: git.Policy, data: dict, shas: list[str], *, records=None) -> list[dict]:
    issues = []
    history = set(shas)
    target = data.get("target")
    if target and data["versions"].get(target, {}).get("status") not in {"planned", "in-development"}:
        issues.append({"code": "inactive-release-target", "version": target})
    for value, items in data.get("deployments", {}).items():
        for item in items:
            sha = item.get("commit")
            if sha is not None and (sha not in history or changelog.version(project.root, rules, sha)[0] != value):
                issues.append({"code": "deployment-commit-mismatch", "version": value, "commit": sha})
    if any(item["status"] == "published" for item in data["versions"].values()):
        available = tags(project, rules, shas) if records is None else records
        verified, invalid = publication_evidence(data, shas, available)
        issues.extend({"code": "publication-evidence-mismatch", "version": value} for value in invalid)
        index = ledger.positions(shas)
        start = ledger.editorial_cutoff(data, index)
        prior_roadmap = None
        traces = data.get("roadmap_publications", {})
        for value, item in verified.items():
            for name in item.get("openspec", []):
                if data.get("changes", {}).get(name, {}).get("released_in") != value:
                    issues.append({"code": "publication-change-mismatch", "version": value, "change": name})
            end = index[item["through"]]
            if item.get("publication_url"):
                candidate = ledger.load(project, item["commit"])
                tagged_record = (candidate or {}).get("versions", {}).get(value, {})
                publication_fields = {"status", "through", "tag", "date", "commit", "publication_url"}
                if (end <= start or tagged_record.get("status") not in {"planned", "in-development"}
                        or {key: val for key, val in tagged_record.items() if key not in publication_fields}
                        != {key: val for key, val in item.items() if key not in publication_fields}):
                    issues.append({"code": "publication-candidate-mismatch", "version": value})
                else:
                    def scope(source):
                        return {sha: entry for sha, entry in source["entries"].items()
                                if start < index.get(sha, -1) <= end}

                    if scope(candidate) != scope(data):
                        issues.append({"code": "publication-scope-mismatch", "version": value})
            if value in traces:
                expected = release_roadmap.roadmap_trace(project, prior_roadmap, item["commit"])
                if item["commit"] != item["through"] or traces[value] != expected:
                    issues.append({"code": "publication-roadmap-mismatch", "version": value})
            if release_roadmap.eligible(value):
                prior_roadmap = item["commit"]
            start = max(start, end)
    return issues


def checked_ledger(project: Project, rules: git.Policy, data: dict, shas: list[str]) -> None:
    if issues := lifecycle_issues(project, rules, data, shas):
        raise Error(f"Release reconciliation failed: {issues}")


def historical_roadmap(project, rules, data, shas):
    known = data.get("roadmap_publications", {})
    added, issues = {}, []
    tag_records = tags(project, rules, shas)
    publications, invalid = publication_evidence(data, shas, tag_records)
    invalid = set(invalid) | {row["version"] for row in lifecycle_issues(project, rules, data, shas, records=tag_records)
                              if row["code"].startswith("publication-")}
    boundary = None
    for value, record in sorted(data["versions"].items(), key=lambda pair: versions.require(pair[0])):
        if record["status"] == "historical":
            issues.append({"version": value, "code": "historical-publication-unattested"})
        if not release_roadmap.eligible(value) or record["status"] != "published":
            continue
        if value in invalid or value not in publications:
            issues.append({"version": value, "code": "historical-publication-boundary-unverified"})
            boundary = False
            continue
        if record["commit"] != record["through"]:
            issues.append({"version": value, "code": "historical-publication-cutoff-differs-from-tag"})
        elif boundary is False:
            issues.append({"version": value, "code": "historical-previous-boundary-unverified"})
        elif value not in known:
            trace = release_roadmap.roadmap_trace(project, boundary, record["commit"])
            issues.extend({"version": value, **row} for row in trace["issues"])
            if any(trace[group] for group in release_roadmap.GROUPS):
                added[value] = trace
        boundary = record["commit"]
    for value in data.get("deployments", {}):
        if value not in publications:
            issues.append({"version": value, "code": "deployment-is-not-publication"})
    return added, issues


def write_views(project: Project, rules: git.Policy, before: dict | None, data: dict, rendered: str, *,
                positions=None, read_version=None, relocate_links=True) -> bool:
    from . import changelog_archives
    from .distribution import apply_changes, current_bytes

    source = ledger.source_path(project)
    main = rules.data["changelog"]["path"]
    if source == main:
        raise Error("The changelog and its source must use distinct paths")
    previous = current_bytes(project, source)
    if ledger.load(project) != before:
        raise Error("The release ledger changed during reconciliation; retry with the current files")
    if positions is None:
        positions = ledger.positions(sequence(project, rules, worktree=True)) if data.get("timeline") else {}
    views, locations = changelog_archives.render(project, rules, data, positions, rendered, read_version=read_version)
    if source in views:
        raise Error("An archive cannot replace the canonical ledger")
    pending = changelog_archives.pending(project, main, views, locations, relocate_links=relocate_links)
    if before != data:
        pending[source] = previous, ledger.serialize(data).encode("utf-8")
    if pending:
        apply_changes(project, pending)
    return bool(pending)


def record_deployment(project: Project, rules: git.Policy, value: str, *, environment: str, evidence: str,
                      commit: str | None, date: str | None, apply: bool) -> dict:
    with project.project_lock() if apply else nullcontext():
        before = require_ledger(project)
        data = deepcopy(before)
        shas = sequence(project, rules)
        item = {"environment": environment, "evidence": evidence}
        if commit is not None:
            item["commit"] = commit
        if date is not None:
            item["date"] = date
        deployments = data.setdefault("deployments", {}).setdefault(value, [])
        if item not in deployments:
            deployments.append(item)
        ledger.validate(data)
        checked_ledger(project, rules, data, shas)
        rendered = ledger.render_history(project, rules, data, ledger.positions(shas))
        changed = write_views(project, rules, before, data, rendered) if apply else False
        return {"ok": True, "dry_run": not apply, "changed": changed, "version": value, "deployment": item}


def require_ledger(project: Project) -> dict:
    data = ledger.load(project)
    if data is None:
        raise Error("No release ledger. Run blueprint changelog migrate for a preview.")
    return data


def changelog_view(project: Project, rules: git.Policy, *, apply: bool = False, index_only: bool = False) -> dict:
    from . import changelog_archives
    from .distribution import apply_changes

    if apply and not index_only:
        with project.project_lock():
            path = rules.data["changelog"]["path"]
            result, pending = prepared_views(project, rules)
            if pending:
                apply_changes(project, pending)
            return {"ok": True, "changed": bool(pending), "path": path,
                    **({"files": result["files"]} if len(result["files"]) > 1 else {})}
    if not index_only:
        return prepared_views(project, rules)[0]
    data = require_ledger(project)
    shas = sequence(project, rules, worktree=True)
    if not data.get("timeline"):
        checked_ledger(project, rules, data, shas)
    index = ledger.positions(shas)
    path = rules.data["changelog"]["path"]
    resolver = changelog_references.Resolver(project, path, "")
    redirects = changelog_redirects.verified(project, path, "", data.get("reference_redirects", {}))
    references = {
        sha: found for sha, entry in data["entries"].items()
        if (found := changelog_references.describe(changelog_references.apply_display(
            entry["markdown"], data.get("reference_display", {}), redirects), resolver))
    }
    layout = project.path(changelog_archives.INDEX)
    return {"ok": True, "schema_version": 1, "versions": data["versions"], "target": data.get("target"),
            "changes": data.get("changes", {}), "entries": entry_rows(data, index),
            "reference_details": references, "reference_redirects": data.get("reference_redirects", {}),
            "roadmap_publications": data.get("roadmap_publications", {}),
            **({"navigation": read_json(layout)} if layout.is_file() else {})}


def prepared_views(project, rules):
    from functools import lru_cache
    from . import changelog_archives

    data = require_ledger(project)
    shas = sequence(project, rules, worktree=True)
    if not data.get("timeline"):
        checked_ledger(project, rules, data, shas)
    positions = ledger.positions(shas)
    lookup = lru_cache(maxsize=None)(lambda sha: changelog.version(project.root, rules, sha))
    rendered = ledger.render_history(project, rules, data, positions, read_version=lookup)
    views, locations = changelog_archives.render(project, rules, data, positions, rendered, read_version=lookup)
    main = rules.data["changelog"]["path"]
    pending = changelog_archives.pending(project, main, views, locations)
    return {"ok": True, "would_change": bool(pending), "markdown": views[main], "files": sorted(pending)}, pending


def prepare_draft(project: Project, rules: git.Policy, value: str, *, summary: list[str],
                  milestone: str | None, compatibility: str | None, apply: bool,
                  features=(), approved: bool = False) -> dict:
    root = project.root
    with project.project_lock() if apply else nullcontext():
        before = require_ledger(project)
        data = deepcopy(before)
        policy = ledger.settings(data)
        target = ledger.target_version(value, policy)
        shas = sequence(project, rules)
        checked_ledger(project, rules, data, shas)
        head = shas[-1] if shas else None
        current = versions.parse(changelog.version(root, rules, head)[0])
        records = tags(project, rules, shas)
        if any(versions.compare(versions.require(record["version"]), target) == 0 for record in records):
            raise Error("A tag already exists at this SemVer precedence")
        if current is None or versions.compare(target, current) < 0:
            raise Error("A draft requires a known product version and a target at least as recent")
        allocation = None
        if features:
            if apply and not approved:
                raise Error("Numbering roadmap features requires explicit human approval (--ack approval)")
            kind = versions.kind(target).lower()
            allocation = feature_allocation(project, rules, data, shas, features, kind=kind)
            if value != allocation["suggested"] or milestone not in {None, allocation["milestone"]}:
                raise Error(f"Current allocation is {allocation['suggested']} for {allocation['milestone']}")
        active = data["versions"].get(data.get("target"), {})
        final = data["versions"].get(str(target.truncate()), {})
        active_version = versions.parse(data.get("target"))
        active_family = data["versions"].get(str(active_version.truncate()), {}) if active_version else {}
        if (active_family.get("allocation") and active["status"] in {"planned", "in-development"}
                and active_version.truncate() != target.truncate()):
            raise Error(f"Complete the active roadmap release {data['target']} before preparing a different target")
        item = data["versions"].setdefault(value, {"status": "planned"})
        if item["status"] not in {"planned", "in-development"}:
            raise Error("Only planned or in-development release records can be prepared")
        if target.prerelease and final.get("allocation"):
            item.update(features=final["features"], milestone=final["milestone"], through=final["through"])
        if (item.get("allocation") or final.get("allocation")) and milestone not in {None, item.get("milestone")}:
            raise Error("The milestone of an allocated release cannot be changed")
        if allocation and "allocation" not in item:
            item.update(features=allocation["roadmap_features"], milestone=allocation["milestone"],
                        allocation=allocation["allocation"], through=head)
        if summary:
            item["summary"] = summary
        if milestone:
            item["milestone"] = milestone
        if compatibility:
            item["compatibility"] = compatibility
        if target.prerelease:
            item["final"] = str(target.truncate())
        if current < target:
            item.setdefault("previous", str(current))
        data["target"] = value
        ledger.validate(data)
        index = ledger.positions(shas)
        generated = ledger.render_history(project, rules, data, index)
        if apply:
            write_views(project, rules, before, data, generated, positions=index)
    return {"ok": True, "dry_run": not apply, "target_version": value, "source": ledger.source_path(project),
            "record": item, "head": head}


def entry_rows(data: dict, index: dict[str, int]) -> list[dict]:
    result = []
    blocks, _ = changelog.entries(ledger.projection(data, index))
    for sha, version in ledger.assignment(data, index).items():
        entry = data["entries"][sha]
        current = []
        in_summary = False
        for line in blocks.get(sha, []):
            if line.startswith("#"):
                in_summary = line == "### Résumé de la version"
            if in_summary:
                continue
            if current and line.startswith("  ") and line.strip():
                for row in current:
                    row["description"] += " " + line.strip()
                continue
            current = []
            if not line.startswith(("- ", "* ", "+ ")):
                continue
            changes, description = changelog.qualified_changes(line[2:])
            for emoji, kind, scopes, breaking in changes:
                current.append({
                    "sha": sha, "version": version, "emoji": emoji, "type": kind,
                    "scopes": [s.strip() for s in (scopes or "").split(",") if s.strip()],
                    "description": description, "modules": entry.get("modules", []),
                    "compatibility": "breaking" if breaking else entry.get("compatibility", "unknown"),
                    "breaking_qualified": bool(breaking and git.normalize_emoji(emoji) == git.normalize_emoji("💥")),
                    **{k: entry.get(k, []) for k in ("references", "openspec", "migrations", "commits", "tasks",
                                                      "features", "compatibility_notes")},
                })
            result.extend(current)
    return result


def query_entries(project: Project, rules: git.Policy, *, version=None, series=None, module=None, kind=None,
                  breaking=False, migration=False, openspec=None, since_stable=False, limit=30,
                  after_version=None, through_version=None) -> dict:
    data = require_ledger(project)
    shas = sequence(project, rules)
    checked_ledger(project, rules, data, shas)
    index = ledger.positions(shas)
    rows = entry_rows(data, index)
    if version == "unreleased":
        cutoff = ledger.editorial_cutoff(data, index)
        rows = [row for row in rows if row["version"] is None and index.get(row["sha"], -1) > cutoff]
    elif version:
        versions.require(version)
        rows = [row for row in rows if row["version"] == version]
    if series:
        if not re.fullmatch(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.x", series):
            raise Error("Use a version series such as 0.1.x")
        rows = [row for row in rows if row["version"] and row["version"].startswith(series[:-1])]
    lower = versions.require(after_version) if after_version else None
    upper = versions.require(through_version) if through_version else None
    if lower is not None and upper is not None and versions.compare(lower, upper) >= 0:
        raise Error("The version interval must be increasing")

    def within(value: str | None) -> bool:
        if lower is None and upper is None:
            return True
        parsed = versions.parse(value)
        return parsed is not None and (lower is None or parsed > lower) and (
            upper is None or versions.compare(parsed, upper) <= 0
        )

    rows = [row for row in rows if within(row["version"])]
    if since_stable:
        stable = next((item for value, item in reversed(ledger.released(data, index))
                       if not versions.require(value).prerelease), None)
        if stable:
            rows = [row for row in rows if index.get(row["sha"], -1) > index[stable["through"]]]
    rows = [row for row in rows if (not module or module in row["modules"] or module in row["scopes"])
            and (not kind or kind == row["type"]) and (not breaking or row["compatibility"] == "breaking")
            and (not migration or row["migrations"]) and (not openspec or openspec in row["openspec"])]
    if not 1 <= limit <= 1000:
        raise Error("Query limit must be between 1 and 1000")
    selected = {value: item for value, item in data["versions"].items()
                if (value == version or series and value.startswith(series[:-1])
                    or not version and not series and (migration or openspec or lower or upper))
                and within(value) and (not migration or item.get("migrations") or item.get("migration_details"))
                and (not openspec or openspec in item.get("openspec", []))}
    _, archive = ledger.archive_sections(data)
    return {"ok": True, "total": len(rows), "entries": rows[:limit], "versions": selected,
            "archive": {value: content for value, content in archive.items() if value in selected}}


def metadata_issues(project: Project, rules: git.Policy, data: dict, shas: list[str], *, at: str | None = None,
                    release_checks: bool = True, rendered: str | None = None) -> list[dict]:
    issues = []
    path = rules.data["changelog"]["path"]
    index = ledger.positions(shas)
    history_commits = {}
    text = rendered if rendered is not None else ledger.render_history(project, rules, data, index, at=at)
    valid = changelog.reference_checker(project, path, text, at)
    redirects = data.get("reference_redirects", {})

    def linked_source(reference: str) -> bool:
        try:
            href = changelog.project_reference_href(reference, path)
            if href in redirects:
                return valid(redirects[href])
            if "://" in reference or "#" in reference or "?" in reference:
                return valid(href)
            for candidate in dict.fromkeys((reference, unquote(reference))):
                relative = portable(candidate)
                if at:
                    if changelog.snapshot_bytes(project.root, at, relative) is not None:
                        return True
                elif project.path(relative).is_file():
                    return True
            return False
        except (Error, ValueError):
            return False

    def references(subject: str, item: dict) -> None:
        for key in ("references", "migrations", "tasks", "audits"):
            for reference in item.get(key, []):
                if not linked_source(reference):
                    issues.append({"code": "invalid-ledger-reference", "subject": subject, "reference": reference})
        for note in item.get("compatibility_notes", []):
            for reference in note.get("references", []):
                if not valid(reference):
                    issues.append({"code": "invalid-compatibility-reference", "subject": subject,
                                   "reference": reference})

    for sha, item in data["entries"].items():
        references(sha, item)
        if sha in index and item.get("consolidation"):
            from .changelog_merge import provenance_matches

            if not provenance_matches(project, rules, sha, item, data["entries"]):
                issues.append({"code": "merge-provenance-mismatch", "sha": sha})
        if sha not in index or not item.get("commits"):
            continue
        integrated = git.commit(project.root, sha)
        if len(integrated.parents) < 2:
            issues.append({"code": "non-merge-change-commits", "sha": sha})
            continue
        children = git.output(project.root, "rev-list", sha, "^" + integrated.parents[0]).splitlines()
        allowed = set(children) - {sha}
        for other in item["commits"]:
            if other not in allowed or other in history_commits:
                issues.append({"code": "invalid-or-duplicate-change-commit", "sha": sha, "commit": other})
            history_commits[other] = sha
    if not release_checks:
        return issues
    for value, item in data["versions"].items():
        references(value, item)
        for migration in item.get("migration_details", []):
            details = [("validation", linked_source), ("guide", valid)]
            for field, verifies in details:
                if (reference := migration.get(field)) and not verifies(reference):
                    issues.append({"code": "invalid-migration-evidence", "subject": value, "reference": reference})
            if "command" in migration and not migration_command(migration["command"]):
                issues.append({"code": "unknown-migration-command", "subject": value, "command": migration["command"]})
    issues.extend(lifecycle_issues(project, rules, data, shas))
    for name, item in data.get("changes", {}).items():
        references(name, item)
        for dependency in item.get("dependencies", []):
            if dependency == name or dependency not in data["changes"]:
                issues.append({"code": "invalid-change-dependency", "change": name, "dependency": dependency})
    return issues


def migration_command(command: str) -> bool:
    try:
        args = split(command)
    except ValueError:
        return False
    if not args:
        return False
    if args[0] != "blueprint":
        # External commands require human verification with the cited migration test.
        return True
    if len(args) == 1 or any(option in {"-h", "--help", "--version"} for option in args[1:]):
        return False
    from .cli import parser

    with redirect_stderr(StringIO()):
        try:
            parser().parse_args(args[1:])
        except SystemExit:
            return False
    return True


def openspec_locations(project: Project, folder: str, references, *, at: str | None = None) -> dict:
    base = project.path(folder)
    candidates: dict[str, list[tuple[str, str]]] = {}
    if at:
        paths = git.output(project.root, "ls-tree", "-r", "--name-only", at, "--", ":(literal)" + folder).splitlines()
    else:
        paths = [p.relative_to(project.root).as_posix() for p in base.glob("*/proposal.md")]
        paths += [p.relative_to(project.root).as_posix() for p in base.glob("archive/*/proposal.md")]
    references = set(references)
    for path in sorted(paths):
        parts = path.removeprefix(folder + "/").split("/")
        if parts[-1] != "proposal.md" or len(parts) not in (2, 3):
            continue
        archived = len(parts) == 3 and parts[0] == "archive"
        if len(parts) == 3 and not archived:
            continue
        name = parts[-2]
        location = path.rsplit("/", 1)[0]
        state = "archived" if archived else "active"
        alias = DATED_CHANGE.fullmatch(name) if archived else None
        identities = [name, alias[1]] if alias else [name]
        owners = references.intersection(identities)
        for identity in owners:
            candidates.setdefault(identity, []).append((location, "ambiguous" if len(owners) > 1 else state))
    return candidates


def release_targets(target: str) -> set[str]:
    return {target, str(versions.require(target).truncate())}


def release_records(data: dict, target: str) -> list[dict]:
    return [data["versions"][value] for value in sorted(release_targets(target)) if value in data["versions"]]


def targeted_changes(data: dict, target: str | None) -> list[dict]:
    targets = release_targets(target) if target else set()
    return [item for item in data.get("changes", {}).values() if item["targets"][-1] in targets
            and item.get("status") not in {"abandoned", "deferred"}]


def minimum_kind(current, policy: dict, *, breaking: bool, feature: bool) -> str:
    if breaking:
        return "MINOR" if current and current.major == 0 and policy["breaking_pre_1"] == "minor" else "MAJOR"
    return "MINOR" if feature else "PATCH"


RELEASE_TYPES = ("PATCH", "MINOR", "MAJOR")


def version_type(target, previous, policy: dict, *, breaking: bool, feature: bool, explicit: bool) -> dict:
    final = target.truncate()
    actual = versions.kind(final, previous)
    minimum = minimum_kind(previous or final, policy, breaking=breaking, feature=feature)
    strict = policy["versioning"] == "semver_strict"
    reset = (not strict or actual == "PATCH" or
             final.patch == 0 and (actual != "MAJOR" or final.minor == 0))
    compatible_major = bool(strict and explicit and previous and previous.major and actual == "MAJOR" and not breaking)
    return {"check": "release-type-compatibility",
            "ok": reset and not compatible_major and RELEASE_TYPES.index(actual) >= RELEASE_TYPES.index(minimum),
            "actual": actual, "minimum": minimum, "components_reset": reset}


def prerelease_base(data: dict, current):
    if not current.prerelease:
        return None
    final = current.truncate()
    for value in (str(final), str(current)):
        previous = versions.parse(data["versions"].get(value, {}).get("previous"))
        if previous and previous.truncate() < final:
            return previous
    return None


def breaking_evidence(project, rules, data, commits, messages, rows) -> bool:
    def qualified(item, result):
        subject = item.message.splitlines()
        match = git.SUBJECT.fullmatch(subject[0]) if subject else None
        return bool(result["ok"] and result["breaking"] and match and match[4]
                    and git.normalize_emoji(match[1]) == "💥")

    root = project.root
    integrations = {item.sha: item for item in commits}
    qualified_commits = {item.sha for item, result in zip(commits, messages) if qualified(item, result)}
    for row in rows:
        sha = row["sha"]
        entry = data["entries"][sha]
        if not row["breaking_qualified"] or "**BREAKING CHANGE**" not in entry["markdown"]:
            continue
        if sha in qualified_commits:
            return True
        item = integrations[sha]
        merged = row.get("commits", [])
        if merged and len(item.parents) > 1:
            actual = set(git.output(root, "rev-list", sha, "^" + item.parents[0]).splitlines())
            for child_sha in actual.intersection(merged) - {sha}:
                child = git.commit(root, child_sha)
                if qualified(child, git.committed_message(root, rules, child)):
                    return True
    return False


def feature_allocation(project: Project, rules: git.Policy, data: dict, shas: list[str], features, *,
                       kind: str | None = None) -> dict:
    from .roadmap import Roadmap

    head = shas[-1] if shas else None
    branch = git.query(project.root, "symbolic-ref", "-q", "HEAD").stdout.strip()
    if not head or branch != f"refs/heads/{rules.data['main_branch']}" or git.revision(project.root, "HEAD") != head:
        raise Error("Roadmap allocation requires the committed main candidate")
    planning = Roadmap(project, at=head)
    if not planning.configured or planning.data != Roadmap(project).data or planning.issues():
        raise Error("Validate and commit the roadmap before allocating a release")
    selected = sorted({planning.resolve_id(key) for key in features})
    if any(key not in planning.features or planning.features[key]["targets"] for key in selected):
        raise Error("Select roadmap features without a numbered delivery target")
    milestones = {key.rsplit("-", 1)[0] for key in selected}
    if len(milestones) != 1:
        raise Error("Group features from the same milestone")
    milestone = milestones.pop()
    result = {"ok": True, "roadmap_features": selected, "milestone": milestone}
    active = data.get("target")
    for value, item in data["versions"].items():
        if versions.require(value).prerelease and data["versions"].get(item["final"], {}).get("allocation"):
            continue
        assigned = {planning.resolve_id(key) for key in item.get("features", [])}
        if not assigned.intersection(selected):
            continue
        if (active and versions.require(active).truncate() == versions.require(value) and item.get("allocation")
                and item["status"] in {"planned", "in-development"}
                and assigned == set(selected) and kind in {None, versions.kind(versions.require(value)).lower()}):
            return result | {"suggested": value, "allocation": item["allocation"]}
        raise Error(f"These features already belong to release {value}")
    if data["versions"].get(active, {}).get("status") in {"planned", "in-development"}:
        raise Error(f"Complete the active release {active} before numbering roadmap features")
    for key in selected:
        pending = {name: values for name, values in planning.delivery_blockers(key).items() if values}
        if pending:
            raise Error(f"Feature {key} has outstanding acceptance, evidence or dependencies: {pending}")
    kind = kind or "minor"
    if kind not in {"minor", "patch"}:
        raise Error("Choose a minor or patch allocation for unnumbered features")
    review = audit.status(project, rules, shas, committed_only=True)
    requires_global = any(planning.features[key]["audit"] == "global" for key in selected)
    if not review["approved"] or (requires_global and not any(
        report["eligible"] and report["scope"] == "global" and report["verdict"] == "approved"
        for report in review["reports"]
    )):
        raise Error("An approved independent audit of the unnumbered candidate is required, with blockers resolved")
    current = versions.require(changelog.version(project.root, rules, head)[0])
    if current.prerelease:
        raise Error("Complete the current pre-release family before numbering new roadmap features")
    proposal(project, rules, requested=kind)
    records = tags(project, rules, shas)
    tagged = [versions.require(row["version"]).truncate() for row in records
              if row["version_matches"] and not row["prerelease"]]
    base = max([current.truncate(), *tagged])
    occupied = {str(versions.require(value).truncate()) for value in [
        *planning.releases, *data["versions"], *(row["version"] for row in records)
    ]}
    increment = f"next_{kind}"
    target = getattr(base, increment)()
    while str(target) in occupied:
        target = getattr(target, increment)()
    return result | {"suggested": str(target), "base": str(base), "type": kind.upper(),
                     "allocation": {"candidate": head, "audit": review["latest"]},
                     "review_required": True}


def proposal(project: Project, rules: git.Policy, *, channel: str | None = None,
             requested: str | None = None, features=()) -> dict:
    if features:
        if channel:
            raise Error("Allocate a stable release number before preparing pre-release channels")
        return feature_allocation(project, rules, require_ledger(project),
                                  sequence(project, rules), features, kind=requested)
    data = ledger.load(project) or {"entries": {}, "versions": {}}
    policy = ledger.settings(data)
    shas = sequence(project, rules)
    root = project.root
    declared = changelog.version(root, rules, shas[-1] if shas else None)[0]
    records = tags(project, rules, shas)
    stable = next((row for row in records if row["version_matches"] and not row["prerelease"]), None)
    index = ledger.positions(shas)
    start = max(index[stable["commit"]] + 1 if stable else 0, ledger.editorial_cutoff(data, index) + 1)
    current = versions.parse(stable["version"] if stable else declared)
    previous = prerelease_base(data, current) if current else None
    base = previous or current
    explicit = "versioning" in data.get("policy", {})
    report = changelog.scan(project, rules)
    relevant = [item for item in report["documented"] + report["missing"] if index[item["sha"]] >= start]
    paths = sorted(set().union(*(git.changed(root, git.commit(root, item["sha"])) for item in relevant)))
    rows = [row for row in entry_rows(data, index) if index.get(row["sha"], -1) >= start]
    target = data.get("target")
    declared_version = versions.parse(declared)
    evidence_target = target or (declared if declared_version and declared_version.prerelease else None)
    changes = targeted_changes(data, evidence_target)
    record = data["versions"].get(target, {})
    family = release_records(data, evidence_target) if evidence_target else []
    breaking = (any(item["breaking"] or data["entries"].get(item["sha"], {}).get("compatibility") == "breaking"
                    for item in relevant)
                or any(item.get("compatibility") == "breaking" for item in [*rows, *changes, *family]))
    feature = (any(item["type"] == "feat" for item in relevant + rows)
               or any(item.get("change_type") == "feat" for item in changes))
    kind = minimum_kind(base, policy, breaking=breaking, feature=feature).lower()
    if requested:
        levels = ("patch", "minor", "major")
        if levels.index(requested) < levels.index(kind):
            raise Error(f"Release evidence requires at least {kind}")
        if requested == "major" and base and base.major and not breaking and policy["versioning"] == "semver_strict":
            raise Error("Strict SemVer requires a stable public compatibility break for a major release")
        kind = requested
    if channel and channel not in policy["channels"]:
        raise Error("Pre-release channel is not enabled")
    recommended = None
    initial_target = False
    if current:
        final = current.truncate()
        eligible_initial = not (requested or stable or channel or breaking) and target == declared and (
            record.get("status") in {"planned", "in-development"} and not current.prerelease)
        if eligible_initial and version_type(final, None, policy, breaking=False, feature=feature, explicit=explicit)["ok"]:
            recommended = current
            kind = versions.kind(final).lower()
            initial_target = True
        elif (current.prerelease and not requested and
              version_type(final, previous, policy, breaking=breaking,
                           feature=feature, explicit=explicit)["ok"]):
            recommended = final
            kind = versions.kind(final, previous).lower()
        elif requested or relevant or changes or breaking or current.prerelease:
            recommended = getattr(base.truncate(), f"next_{kind}")()
            if recommended < current:
                recommended = getattr(current.truncate(), f"next_{kind}")()
        if channel and recommended:
            used = [versions.require(row["version"]) for row in records]
            used.extend(versions.require(v) for v in {*data["versions"], *([declared] if declared else [])})
            series = [int(v.prerelease[1]) for v in used if v.truncate() == recommended and len(v.prerelease) == 2
                      and v.prerelease[0] == channel and v.prerelease[1].isdigit()]
            recommended = versions.require(f"{recommended}-{channel}.{max(series, default=0) + 1}")
    roadmap_target = None
    roadmap_features = []
    if policy["versioning"] == "product_evolution":
        from .roadmap import Roadmap

        plan = Roadmap(project)
        if plan.configured and not plan.issues():
            roadmap_target = plan.next()["target"]
            if roadmap_target:
                roadmap_features = sorted(key for key, feature in plan.features.items()
                                          if roadmap_target in feature["targets"]
                                          and feature["state"] not in {"abandoned", "deferred"})
            if roadmap_target and current and not requested and not channel:
                planned = versions.require(roadmap_target)
                decision = version_type(planned, base, policy, breaking=breaking, feature=feature, explicit=explicit)
                if planned > current and decision["ok"]:
                    recommended, kind, initial_target = planned, decision["actual"].lower(), False
    return {"ok": True, "base": str(current) if current else None,
            "policy": policy["versioning"], "roadmap_target": roadmap_target, "roadmap_features": roadmap_features,
            "major_justification_required": kind == "major",
            "base_evidence": "stable-tag" if stable else "declared-version" if declared else "missing",
            "target": target, "suggested": str(recommended) if recommended else None,
            "initial_release_candidate": initial_target,
            "type": kind.upper(), "breaking": breaking, "features": feature, "uncovered_commits": len(report["missing"]),
            "modules": sorted(set().union(*(set(row["modules"]) for row in rows), record.get("modules", {}), {
                path.split("/")[path.split("/").index("modules") + 1] for path in paths
                if path.startswith((".blueprint/modules/", "code/template/.blueprint/modules/"))
                and len(path.split("/")) > path.split("/").index("modules") + 1
            })), "audit": audit_plan(policy, kind.upper(), paths, breaking=breaking),
            "review_required": True}


def audit_plan(policy: dict, kind: str, paths: list[str], *, breaking: bool = False) -> list[str]:
    audit = policy["audit"]
    checks = list(dict.fromkeys(["targeted", "changelog", "notes", "tests", "compatibility", *audit[kind]]))
    if breaking or any(path == rule or rule.endswith("/") and path.startswith(rule)
                       for path in paths for rule in audit["risk_paths"]):
        checks.extend(check for check in ("global", "copier", "migrations") if check not in checks)
    if kind == "MAJOR":
        checks.append("elephant-goldfish-required")
    elif "global" in checks:
        checks.append("independent-global-audit")
    return checks


def notes(project: Project, rules: git.Policy, value: str, *, consolidated: bool = False) -> str:
    data = require_ledger(project)
    shas = sequence(project, rules)
    checked_ledger(project, rules, data, shas)
    return render_notes(data, ledger.positions(shas), value, consolidated=consolidated,
                        path=rules.data["changelog"]["path"])


def render_notes(data: dict, index: dict[str, int], value: str, *, consolidated: bool = False,
                 path="CHANGELOG.md") -> str:
    policy = ledger.settings(data)
    version = ledger.target_version(value, policy)
    if value not in data["versions"]:
        raise Error("Version is missing from the release ledger")
    record = data["versions"][value]
    if record["status"] == "historical":
        _, archive = ledger.archive_sections(data)
        return "\n".join([*ledger.version_section(value, record, policy), "", archive.get(value, "")]).rstrip() + "\n"
    groups = {value}
    if consolidated and not version.prerelease:
        groups |= {other for other in data["versions"] if versions.require(other).prerelease
                   and versions.require(other).truncate() == version}
    if record["status"] in {"planned", "in-development"}:
        groups.add(None)
    lines = ledger.version_section(value, record, policy, trace=data.get("roadmap_publications", {}).get(value), path=path)
    grouped = {}
    cutoff = ledger.editorial_cutoff(data, index)
    for row in entry_rows(data, index):
        if index.get(row["sha"], -1) > cutoff and row["version"] in groups:
            grouped.setdefault(row["type"], []).append(row)
    for kind, rows in grouped.items():
        lines += ["", f"#### {policy['categories'].get(kind, kind)}", ""]
        for row in rows:
            scopes = f"({', '.join(row['scopes'])})" if row["scopes"] else ""
            marker = "!" if row["breaking_qualified"] else ""
            lines.append(f"- {row['emoji']} {kind}{scopes}{marker}: {row['description']} (`{row['sha']}`)")
    return "\n".join(lines).rstrip() + "\n"


def module_report(project: Project, catalog: dict) -> dict:
    lock = modules.lock_check(project, catalog)
    selected = lock["modules"]
    return {"ok": True, "blueprint": lock["blueprint_version"], "modules": [{
        "id": name, "module_version": item["module_version"], "tool_version": item.get("tool_version"),
        "active": name in selected, "locked": selected.get(name), "compatibility": item.get("compatibility", {}),
        "dependencies": item["dependencies"], "maturity": item.get("maturity"),
        "contracts": item.get("contracts", []), "migrations": item.get("migrations", []),
        "history": item.get("history", []),
    } for name, item in sorted(catalog.items())]}
