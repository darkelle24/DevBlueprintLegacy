"""Read-only release readiness checks and GitHub event reporting."""

from __future__ import annotations

import re
from contextlib import contextmanager, nullcontext
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

from . import audit, changelog, changelog_merge, modules, release_ledger, release_manager, release_roadmap, roadmap, versions
from .core import Error, Project, atomic_write, bundled, json_text, linked, read_json, scoped
from .git_standard import (
    SHA, Policy, boundary, changed, commit, committed_message, empty_main, history, message_result, output, repo, require_full_history,
    policy as git_policy, query, revision, validate_items, version_sources,
)


ACKNOWLEDGEMENTS = ("tests", "migrations", "notes", "approval", "roadmap")


def release(project: Project, rules: Policy, acknowledgements: set[str], *, check: bool,
            target: str | None = None, exact: bool = False, draft: dict | None = None,
            tagged_at: str | None = None, module_project: Project | None = None) -> dict:
    root = repo(project)
    sequence = [] if tagged_at is None and empty_main(root, rules) else history(root, rules, at=tagged_at)
    head = sequence[-1] if sequence else None
    read_at = head if exact or tagged_at else None
    ledger = release_ledger.load(project, read_at)
    legacy_view = bool(tagged_at and ledger and not ledger.get("policy", {}).get("require_publication_receipt"))
    report = changelog.scan(project, rules, at=read_at, legacy_view=legacy_view)
    first = boundary(sequence, rules.data["changelog"]["start_after"])
    version = report["version"]
    if target is not None and not changelog.semver(target):
        raise Error("Target version must be valid Semantic Versioning")
    target = target or version
    preparing = bool(target and target != version)
    tag = rules.data["release"]["tag_prefix"] + target if target else None
    if draft is not None and ledger is not None:
        ledger = ledger | {"target": target, "versions": ledger["versions"] | {target: draft}}
    if ledger is not None and target:
        release_ledger.target_version(target, release_ledger.settings(ledger))
    audits = audit.status(project, rules, sequence, target, committed_only=True)
    bump = report["last_version_change"]
    audited_before_bump = True
    if not preparing and bump:
        before_bump = sequence[:sequence.index(bump)]
        prior_review = audit.status(project, rules, before_bump, target, committed_only=True)
        sources = version_sources(rules.data)
        parent = before_bump[-1]
        initial_version, _ = changelog.version(root, rules, parent)
        item = commit(root, bump)
        audited_before_bump = bool(
            prior_review["approved"] and initial_version and sources and len(item.parents) == 1
            and changed(root, item) == {source["path"] for source in sources}
            and all(audit.only_version_edit(root, rules, parent, bump, source, initial_version, target)
                    for source in sources)
        )
    branch = f"refs/heads/{rules.data['main_branch']}"
    on_main = tagged_at is not None or query(root, "symbolic-ref", "-q", "HEAD").stdout.strip() == branch
    statuses = [
        {"check": "main-with-history", "ok": bool(sequence and on_main)},
        {"check": "clean-working-tree", "ok": not output(root, "status", "--porcelain", "--untracked-files=all")},
        {"check": "commit-messages", **validate_items(root, rules, sequence[first:])},
        {"check": "changelog-coverage", "ok": report["ok"], "missing": len(report["missing"]),
         "issues": len(report["issues"])},
        {"check": "product-version", "ok": report["version_state"] == "known" and not report["warnings"]},
        {"check": "independent-audit", "ok": audits["approved"] and audited_before_bump,
         "available": audits["available"], "latest": audits["latest"], "state": audits["latest_state"],
         "audited_before_version_change": audited_before_bump,
         "blocking": audits["blocking"], "issues": audits["issues"]},
        {"check": "version-sources", "ok": bool(version and all(
            changelog.version(root, rules, report["head"], spec=spec) == (version, "known")
            for spec in version_sources(rules.data)
        ))},
        {"check": "available-local-tag", "ok": bool(tag
            and not query(root, "check-ref-format", f"refs/tags/{tag}").returncode
            and query(root, "show-ref", "--verify", "--quiet", f"refs/tags/{tag}").returncode == 1)},
    ]
    if ledger is not None and target:
        tagged = release_manager.tags(project, rules, sequence)
        equivalents = [row["tag"] for row in tagged if row["tag"] != (tag if tagged_at else None)
                       and versions.compare(versions.require(row["version"]), versions.require(target)) == 0]
        statuses.append({"check": "unused-semver-precedence", "ok": not equivalents, "tags": equivalents})
        if tagged_at:
            statuses = [row for row in statuses if row["check"] not in {"available-local-tag", "clean-working-tree"}]
            statuses.append({"check": "exact-publication-tag", "ok": not preparing and any(
                row["tag"] == tag and row["commit"] == tagged_at and row["version_matches"] for row in tagged)})
    if rules.data["release"]["monotonic_versions"]:
        changes = [item["sha"] for item in report["missing"] + report["documented"] if item["version_changed"]
                   and item["previous_version"]
                   and versions.compare(versions.require(item["version"]), versions.require(item["previous_version"])) <= 0]
        valid_target = not preparing or bool(version and changelog.semver(target) > changelog.semver(version))
        statuses.append({"check": "version-precedence", "ok": not changes and valid_target, "commits": changes})
    release_policy = rules.data["release"]
    legacy_roadmap = release_policy["roadmap"]
    planning = roadmap.Roadmap(project, at=read_at, rules=rules)
    plan = []
    if ledger is not None and target:
        plan, extra = structured_checks(project, rules, ledger, target, sequence, version, audits, preparing,
                                        planning=planning, read_at=read_at, module_project=module_project or project)
        statuses.extend(extra)
    elif planning.releases or planning.features:
        statuses.append({"check": "roadmap-traceability", "ok": False, "reason": "release-ledger-required"})
    if planning.configured or legacy_roadmap:
        roadmap_exists = planning.configured or (
            changelog.snapshot_bytes(root, read_at, legacy_roadmap) is not None if read_at
            else project.path(legacy_roadmap).is_file()
        )
        statuses.append({"check": "roadmap", "ok": roadmap_exists and "roadmap" in acknowledgements,
                         "evidence": "human"})
    for item in ("tests", "migrations", "notes", "approval"):
        statuses.append({"check": item, "ok": item in acknowledgements, "evidence": "human"})
    ready = all(status["ok"] for status in statuses)
    return {"ok": ready if check else True, "ready": ready, "project": report["project"], "branch": report["branch"],
            "product_version": version, "target_version": target, "suggested_local_tag": tag, "checks": statuses,
            "schema_version": 1, "head": report["head"], "phase": "pre-version" if preparing else "pre-release",
            "changelog": report["path"], "audit_plan": plan}


def structured_checks(project, rules, ledger, target, sequence, declared, audits, preparing, *,
                      planning, read_at, module_project):
    policy = release_ledger.settings(ledger)
    candidate = ledger["versions"].get(target, {})
    version = versions.require(target)
    current = versions.parse(declared)
    final = version.truncate()
    previous = current if current and current.truncate() != final else versions.parse(candidate.get("previous"))
    if previous and previous.truncate() == final:
        previous = release_manager.prerelease_base(ledger, previous)
    head = sequence[-1] if sequence else None
    tagged = release_manager.tags(project, rules, sequence)
    prior = next((tag for tag in tagged if tag["version_matches"] and not tag["prerelease"]
                  and versions.require(tag["version"]) < final), None)
    if prior:
        previous = versions.require(prior["version"])
    start = max(boundary(sequence, prior["commit"]) if prior else 0,
                release_ledger.editorial_cutoff(ledger, release_ledger.positions(sequence)) + 1)
    commits = [commit(project.root, sha) for sha in sequence[start:]]
    touched = sorted(set().union(*(changed(project.root, item) for item in commits)))
    messages = [committed_message(project.root, rules, item) for item in commits]
    rows = [row for row in release_manager.entry_rows(ledger, release_ledger.positions(sequence))
            if row["sha"] in sequence[start:]]
    changes = release_manager.targeted_changes(ledger, target)
    family = release_manager.release_records(ledger, target)
    breaking = (any(row.get("compatibility") == "breaking" for row in [*family, *rows, *changes])
                or any(item["breaking"] for item in messages))
    advanced = "versioning" in ledger.get("policy", {})
    feature = (any(item.get("change_type") == "feat" for item in changes)
               or bool((prior or advanced) and any(item["type"] == "feat" for item in [*messages, *rows])))
    type_check = release_manager.version_type(final, previous, policy, breaking=breaking, feature=feature,
                                             explicit=advanced)
    kind = type_check["actual"]
    plan = release_manager.audit_plan(policy, kind, touched, breaking=breaking)
    functional_major = kind == "MAJOR" and policy["versioning"] == "product_evolution"
    migration_details = candidate.get("migration_details", [])
    mandatory_migrations = any(item["required"] for item in migration_details)
    statuses = [
        {"check": "release-summary", "ok": bool(candidate.get("summary"))},
        {"check": "release-record", "ok": candidate.get("status") in {"planned", "in-development"}},
        {"check": "release-target", "ok": ledger.get("target") in {None, target}},
        type_check,
        {"check": "compatibility", "ok": candidate.get("compatibility") in {"compatible", "breaking"}
         and (not breaking or candidate["compatibility"] == "breaking" and kind != "PATCH"
              and bool(mandatory_migrations or candidate.get("migration_exemption")
                       or not advanced and candidate.get("migrations")))},
    ]
    if advanced and breaking:
        statuses.append({"check": "breaking-evidence",
                         "ok": release_manager.breaking_evidence(project, rules, ledger, commits, messages, rows)})
    if advanced and audits["pending_p2"]:
        pending = sorted(set(audits["pending_p2"]) - candidate.get("p2_decisions", {}).keys())
        statuses.append({"check": "p2-decisions", "ok": not pending, "pending": pending})
    if functional_major:
        fields = ("major_justification", "generation_changes", "release_changes")
        statuses.append({"check": "generation-value", "ok": all(candidate.get(key) for key in fields),
                         "required": list(fields)})
    if migration_details or advanced and breaking:
        metadata = release_manager.metadata_issues(project, rules, ledger, sequence, at=head)
        issues = [item for item in metadata if item.get("subject") == target
                  and item["code"] in {"invalid-migration-evidence", "unknown-migration-command", "invalid-ledger-reference"}]
        for migration in migration_details:
            verification = migration.get("verification", {})
            missing = [key for key in ("tools", "tests_passed", "customizations_preserved", "recovery_verified")
                       if not verification.get(key)]
            evidence = migration["validation"]
            try:
                path = project.path(evidence).relative_to(project.root).as_posix()
                committed = bool(head and output(project.root, "ls-tree", "-z", head, "--",
                                                 ":(literal)" + path).partition(" ")[0] in {"100644", "100755"})
            except Error:
                committed = False
            if (migration["required"] or migration.get("command") or breaking) and (missing or not committed):
                issues.append({"code": "unverified-migration", "subject": target, "reference": evidence,
                               "missing_checks": missing, "committed_evidence": committed})
        statuses.append({"check": "migration-evidence", "ok": not issues, "issues": issues})
    if "global" in plan:
        statuses.append({"check": "global-audit", "ok": any(
            report["eligible"] and report["verdict"] == "approved" and report["scope"] == "global"
            for report in audits["reports"]
        )})
    if "architecture" in plan:
        statuses.append({"check": "architecture-audit", "ok": any(
            report["eligible"] and report["verdict"] == "approved" and report["scope"] == "architecture"
            for report in audits["reports"]
        )})
    if "roadmap" in plan and rules.data["release"]["roadmap"] and not planning.configured:
        statuses.append({"check": "release-milestone", "ok": bool(candidate.get("milestone"))})
    try:
        catalog = modules.discover(module_project)
        lock = modules.lock_check(module_project, catalog)
        mismatch = [name for name, value in candidate.get("modules", {}).items()
                    if catalog.get(name, {}).get("module_version") != value]
        statuses.append({"check": "module-compatibility", "ok": not mismatch, "mismatched": mismatch})
        independent_review_available = "elephant-goldfish" in lock["modules"]
    except Error as exc:
        statuses.append({"check": "module-compatibility", "ok": False, "error": str(exc)})
        independent_review_available = False
    if kind == "MAJOR":
        evidence = any(report["eligible"] and report["verdict"] == "approved" and report["scope"] == "global"
                       and report["framework"] == "elephant-goldfish" for report in audits["reports"])
        statuses.append({"check": "elephant-goldfish", "ok": evidence,
                         "state": "verified-evidence" if evidence else
                                  "operator-evidence-required" if independent_review_available else
                                  "external-evidence-required"})
    if planning.releases or planning.features:
        stable_record = ledger["versions"].get(str(final), {})
        allocation = stable_record.get("allocation")
        roadmap_check, _ = roadmap_release_check(project, rules, planning, sequence, str(final),
                                                               candidate, allocation=allocation)
        statuses.append(roadmap_check)
        if allocation:
            allocated = allocation["candidate"]
            earlier = sequence[:sequence.index(allocated) + 1] if allocated in sequence else []
            review = audit.status(project, rules, earlier, committed_only=True) if earlier else {}
            allocated_features = {planning.resolve_id(key) for key in stable_record["features"]}
            duplicates = [value for value, item in ledger["versions"].items()
                          if versions.require(value).truncate() != final
                          and any(planning.resolve_id(key) in allocated_features for key in item.get("features", []))]
            statuses.append({"check": "roadmap-allocation", "ok": bool(
                review.get("approved") and review.get("latest") == allocation["audit"]
                and [planning.resolve_id(key) for key in candidate.get("features", [])]
                == [planning.resolve_id(key) for key in stable_record["features"]] and not duplicates
                and not (prior and versions.require(prior["version"]).truncate() >= final)),
                "candidate": allocated, "audit": allocation["audit"], "duplicates": duplicates})
    if not preparing:
        index = release_ledger.positions(sequence)
        previous_releases = [index[item["through"]] for _, item in release_ledger.released(ledger, index)]
        boundary_index = index.get(candidate.get("through"), -1)
        statuses.append({"check": "release-candidate",
                         "ok": boundary_index > max(previous_releases, default=-1),
                         "through": candidate.get("through")})
    return plan, statuses


def roadmap_release_check(project, rules, planning, sequence, target, candidate, *, allocation=None):
    issues = planning.issues()
    planned = planning.releases.get(target)
    result = {"check": "roadmap-traceability", "ok": False, "issues": issues, "target": target}
    delivered = {planning.resolve_id(key) for key in candidate.get("features", [])}
    milestone = planning.resolve_id(candidate.get("milestone"))
    if allocation and not planned and not issues:
        features = delivered.intersection(planning.features_for(milestone))
        unplanned = delivered - {key for key in features if not planning.features[key]["targets"]}
        blocked = {key: evidence for key in sorted(features)
                   if any((evidence := planning.delivery_blockers(key)).values())}
        changes = {name for key in features for name in planning.features[key].get("changes", [])}
        return result | {"ok": bool(delivered and not unplanned and not blocked),
                         "features": sorted(features), "unplanned": sorted(unplanned),
                         "blocked_features": blocked, "expected_milestone": milestone}, changes
    if issues or planned is None or allocation:
        return result | {"target_declared": planned is not None}, set()

    features = {key: item for key, item in planning.features.items()
                if target in item["targets"] and item["state"] not in {"abandoned", "deferred"}}
    required = {key for key, item in features.items() if item["priority"] == "essential"}
    unplanned = delivered - features.keys()
    missing = required - delivered
    blocked = {}
    changes = set()
    for key in sorted((delivered | required) & features.keys()):
        item = features[key]
        final_delivery = target == item["targets"][-1]
        allowed = roadmap.DONE if final_delivery else roadmap.DONE | {"in-progress"}
        blockers = planning.delivery_blockers(key) if planning.native and final_delivery else planning.blockers(key)
        if item["state"] not in allowed or any(blockers.values()):
            blocked[key] = {"state": item["state"], **blockers}
        if final_delivery:
            changes.update(item.get("changes", []))

    dependencies = set(planned.get("depends_on", []))
    publications = release_manager.published_records(project, rules, sequence) if dependencies else {}
    pending = dependencies - publications.keys()
    milestone_matches = milestone == planned["milestone"]
    return result | {"ok": milestone_matches and not (unplanned or missing or blocked or pending),
                     "features": sorted(features), "unplanned": sorted(unplanned), "missing_features": sorted(missing),
                     "blocked_features": blocked, "pending_versions": sorted(pending, key=versions.require),
                     "expected_milestone": planned["milestone"]}, changes


def verify(project: Project, rules: Policy, value: str) -> dict:
    versions.require(value)
    sequence = release_manager.sequence(project, rules)
    tagged = release_manager.tags(project, rules, sequence)
    report = next((item for item in tagged if item["version"] == value), None)
    data = release_ledger.load(project)
    try:
        issues = release_manager.metadata_issues(project, rules, data, sequence) if data else []
    except Error as exc:
        issues = [{"code": "invalid-release-ledger", "message": str(exc)}]
    verified = value in release_manager.published_records(project, rules, sequence, records=tagged)
    if data and data["versions"].get(value, {}).get("status") == "published" and not verified:
        issues.append({"code": "publication-not-verified", "version": value})
    return {"ok": bool(report and report["version_matches"] and not issues), "version": value,
            "tag": report, "published": verified, "issues": issues}


@contextmanager
def qualification_snapshot(project: Project, sha: str):
    """Materialize declarative inputs without checking out or executing candidate code."""
    root = project.root
    with TemporaryDirectory(prefix="blueprint-release-") as temporary:
        folder = Path(temporary)

        def copy(relative, content):
            if content is not None:
                path = scoped(folder, relative)
                path.parent.mkdir(parents=True, exist_ok=True)
                if path.exists():
                    raise Error("Two tagged inputs map to the same local path")
                path.write_bytes(content)

        copy("project.yml", changelog.snapshot_bytes(root, sha, "project.yml"))
        materialized = Project.load(folder, exact=True)
        paths = ("blueprint.lock.yml", ".blueprint/VERSION", ".blueprint/git/defaults.yml",
                 ".blueprint/git/gitmojis.json", f"{materialized.logical('configuration')}/git.yml")
        for path in paths:
            copy(path, changelog.snapshot_bytes(root, sha, path))
        listing = output(root, "ls-tree", "-rz", sha, "--", modules.MODULE_BASE)
        for row in listing.split("\0"):
            if not row:
                continue
            header, _, path = row.partition("\t")
            mode, kind, oid = header.split()
            if mode not in {"100644", "100755"} or kind != "blob" or not SHA.fullmatch(oid):
                raise Error("Module catalog snapshot must contain only regular Git files")
            blob = query(root, "cat-file", "blob", oid, binary=True)
            if blob.returncode:
                raise Error("Could not read the tagged module catalog")
            copy(path, blob.stdout)
        yield Project(root, materialized.data), git_policy(materialized), materialized


def qualification(project: Project, rules: Policy, value: str, acknowledgements: set[str], *,
                  tagged_at: str | None = None) -> dict:
    if tagged_at is not None:
        if tagged_at not in release_manager.sequence(project, rules):
            raise Error("The publication tag must be on main's first-parent history")
        with qualification_snapshot(project, tagged_at) as (snapshot, tagged_rules, materialized):
            result = release(snapshot, tagged_rules, acknowledgements, check=False, target=value,
                             tagged_at=tagged_at, module_project=materialized)
        paths = []
    else:
        result = release(project, rules, acknowledgements, check=False, target=value, exact=True)
        paths = candidate_input_issues(project, rules, result["head"]) if result["head"] else []
    result["checks"].append({"check": "exact-candidate-inputs", "ok": not paths, "paths": paths})
    result["ready"] = result["ready"] and not paths
    return result | {"validated": result["ready"] and result["phase"] == "pre-release"}


def candidate_input_issues(project: Project, rules: Policy, head: str) -> list[str]:
    root = project.root
    index = output(root, "ls-files", "-v", "-z").rstrip("\0").split("\0")
    hidden_changes = {item[2:] for item in index if item and (item[0] == "S" or item[0].islower())}
    paths = {
        "project.yml", "blueprint.lock.yml", ".blueprint/VERSION", ".blueprint/base.json",
        ".blueprint/git/defaults.yml", ".blueprint/git/gitmojis.json",
        f"{project.logical('configuration')}/git.yml", release_ledger.source_path(project), roadmap.source(project),
        rules.data["changelog"]["path"], *(spec["path"] for spec in version_sources(rules.data)),
    }
    if legacy_path := rules.data["release"]["roadmap"]:
        paths.add(legacy_path)

    catalog_path = project.path(modules.MODULE_BASE)
    if catalog_path.is_dir():
        for folder in catalog_path.iterdir():
            if folder.is_dir() and not folder.name.startswith("."):
                paths.add(f"{modules.MODULE_BASE}/{folder.name}/module.yml")
    changed_inputs = set()
    for path in paths:
        source = project.path(path)
        contents = source.read_bytes().replace(b"\r\n", b"\n") if source.is_file() else None
        snapshot = changelog.snapshot_bytes(root, head, path)
        if snapshot is not None:
            snapshot = snapshot.replace(b"\r\n", b"\n")
        if contents != snapshot:
            changed_inputs.add(path)
    return sorted(hidden_changes | changed_inputs)


def finalize(project: Project, rules: Policy, acknowledgements: set[str], version: str, *, create_tag: bool) -> dict:
    with project.project_lock() if create_tag else nullcontext():
        result = release(project, rules, acknowledgements, check=True, target=version, exact=True)
        result["tag_created"] = False
        input_issues = candidate_input_issues(project, rules, result["head"]) if result["head"] else []
        result["checks"].append({"check": "exact-candidate-inputs", "ok": not input_issues, "paths": input_issues})
        if input_issues:
            result["ok"] = result["ready"] = False
        if result["phase"] != "pre-release":
            result["ok"] = result["ready"] = False
            result["checks"].append({"check": "candidate-version-finalized", "ok": False})
        if not create_tag or not result["ready"]:
            return result
        root = project.root
        if (revision(root, "HEAD") != result["head"]
                or output(root, "status", "--porcelain", "--untracked-files=all")
                or candidate_input_issues(project, rules, result["head"])):
            raise Error("The candidate changed during finalization. Check the current candidate again.")
        target = versions.require(version)
        if any(versions.compare(versions.require(row["version"]), target) == 0
               for row in release_manager.tags(project, rules, [])):
            raise Error("The SemVer precedence was taken during finalization. Check the tags again.")
        command = query(root, "tag", "--", result["suggested_local_tag"], result["head"])
        if command.returncode:
            raise Error("Git could not create the new local tag. Verify that it does not already exist.")
        return result | {"tag_created": True}


def record_publication(project: Project, rules: Policy, value: str, acknowledgements: set[str], *,
                       date: str, url: str, apply: bool) -> dict:
    version = versions.require(value)
    with project.project_lock() if apply else nullcontext():
        before = release_manager.require_ledger(project)
        sequence = release_manager.sequence(project, rules)
        index = release_ledger.positions(sequence)
        tag = rules.data["release"]["tag_prefix"] + value
        tagged = next((row for row in release_manager.tags(project, rules, sequence)
                       if row["tag"] == tag and row["version_matches"]), None)
        if not tagged:
            raise Error("A matching local tag on main is required before recording publication")
        sha = tagged["commit"]
        receipt = {"status": "published", "commit": sha, "tag": tag, "date": date,
                   "through": sha, "publication_url": url}
        existing = before["versions"].get(value, {})
        data = deepcopy(before)
        if existing.get("status") == "published":
            if any(existing.get(key) != expected for key, expected in receipt.items()):
                raise Error("Publication is already recorded with different evidence")
            record = existing
        else:
            if existing.get("status") not in {"planned", "in-development"}:
                raise Error("Publication requires an active candidate record")
            previous = release_ledger.released(before, index)
            if any(versions.require(prior) >= version for prior, _ in previous):
                raise Error("Cannot insert a publication before an existing published version")
            candidate = release_ledger.load(project, sha)
            if not candidate or existing != candidate["versions"].get(value):
                raise Error("The release record differs from the tagged candidate")
            review = qualification(project, rules, value, acknowledgements, tagged_at=sha)
            if not review["validated"]:
                return review | {"ok": False, "dry_run": not apply, "changed": False}
            record = existing | receipt
            data["versions"][value] = record
            if release_roadmap.eligible(value):
                boundary = release_roadmap.previous_boundary(previous)
                data.setdefault("roadmap_publications", {})[value] = release_roadmap.roadmap_trace(project, boundary, sha)
            for name in record.get("openspec", []):
                change = data.setdefault("changes", {}).setdefault(name, {"targets": [value]})
                if change.get("released_in") or change["targets"][-1] != value:
                    raise Error(f"OpenSpec change no longer targets this release: {name}")
                change["released_in"] = value
            if data.get("target") == value:
                del data["target"]

        release_ledger.validate(data)
        issues = release_manager.metadata_issues(project, rules, data, sequence)
        if issues:
            raise Error(f"Release reconciliation failed: {issues}")
        rendered = release_ledger.render_history(project, rules, data, index)
        notes = release_manager.render_notes(data, index, value, path=rules.data["changelog"]["path"])
        if apply and (revision(project.root, f"refs/tags/{tag}") != sha
                      or release_manager.sequence(project, rules) != sequence):
            raise Error("The tag or first-parent history changed during reconciliation; retry")
        changed = release_manager.write_views(project, rules, before, data, rendered) if apply else False
        return {"ok": True, "dry_run": not apply, "changed": changed, "validated": True,
                "version": value, "record": record, "notes": notes,
                **({"roadmap": trace} if (trace := data.get("roadmap_publications", {}).get(value)) else {})}


def prompt(project: Project, rules: Policy, target: str, agent: str) -> str:
    if not changelog.semver(target):
        raise Error("Target version must be valid Semantic Versioning")
    report = changelog.scan(project, rules)
    sequence = [] if not report["head"] else history(project.root, rules, at=report["head"])
    audits = audit.status(project, rules, sequence, target)
    source = bundled(".blueprint/prompts/release.md").read_text(encoding="utf-8").strip()
    return source + "\n\n" + audit.context(project, rules, report, audits, agent=agent, scope="release") + (
        f'\nContrôle candidat \x60blueprint release check --version {target}\x60.'
        f'\nAudit préalable \x60blueprint audit prompt --scope release --version {target} --agent {agent}\x60.\n'
    )


def event_sha(value: object, *, allow_null: bool = False) -> str | None:
    if not isinstance(value, str) or not SHA.fullmatch(value):
        raise Error("GitHub event contains an invalid history bound")
    if set(value) == {"0"}:
        if allow_null:
            return None
        raise Error("GitHub event has an empty Git object ID")
    return value


def acceptable_coverage(report: dict, rules: Policy) -> bool:
    if any(report["structured"] or issue["code"] in {"maintenance-altered-history", "invalid-technical-commit"}
           for issue in report["issues"]):
        return False
    return report["ok"] or not rules.data["changelog"]["blocking_push"]


def analyze_event(project: Project, rules: Policy, event: dict, *, event_name: str | None = None,
                  event_ref: str | None = None) -> tuple[dict, str]:
    root = repo(project)
    branch = rules.data["main_branch"]
    if "pull_request" in event:
        pr = event["pull_request"]
        require_full_history(root)
        base, head = event_sha(pr["base"]["sha"]), event_sha(pr["head"]["sha"])
        revision(root, base)
        revision(root, head)
        target_data = release_ledger.load(project, base) or {}
        if pr["base"]["ref"] != branch and not target_data.get("timeline"):
            return {"ok": True, "status": "skipped", "event": "pull_request"}, ""
        output(root, "merge-base", base, head)
        shas = output(root, "rev-list", "--reverse", f"{base}..{head}").splitlines()
        messages = validate_items(root, rules, shas)
        title = (message_result(rules, pr["title"], subject_only=True)
                 if rules.data["validate_pr_title"] else {"ok": True, "issues": []})
        if target_data.get("timeline"):
            report, _ = changelog_merge.collect(project, rules, base, [head])
            coverage = changelog.scan(project, rules, at=head)
            return {"ok": messages["ok"] and title["ok"] and report["ok"] and coverage["ok"],
                    "status": "checked" if report["ok"] and coverage["ok"] else "changelog-incomplete",
                    "event": "pull_request", "commits": messages, "title": title, "base": base, "head": head,
                    "consolidation": report, "coverage": coverage}, changelog.prompt(project, rules, coverage)
        return {"ok": messages["ok"] and title["ok"], "status": "checked", "event": "pull_request",
                "commits": messages, "title": {key: title[key] for key in ("ok", "issues")},
                "base": base, "head": head}, ""
    if event_name == "workflow_dispatch":
        if event_ref != f"refs/heads/{branch}":
            return {"ok": True, "status": "skipped", "event": "workflow_dispatch"}, ""
        report = changelog.scan(project, rules, at=revision(root, "HEAD"))
        messages = validate_items(root, rules, report["integrated"])
        return {
            "ok": messages["ok"] and acceptable_coverage(report, rules),
            "status": "complete" if report["ok"] else "changelog-incomplete", "event": "workflow_dispatch",
            "commits": messages, "coverage": report,
        }, changelog.prompt(project, rules, report)
    ref = event["ref"]
    if not ref.startswith("refs/heads/") or event.get("deleted"):
        return {"ok": True, "status": "skipped", "event": "push"}, ""
    before, head = event_sha(event["before"], allow_null=True), event_sha(event["after"])
    timeline = (release_ledger.load(project, revision(root, head)) or {}).get("timeline")
    prior_timeline = ((release_ledger.load(project, before) or {}).get("timeline") if before and
                      not query(root, "cat-file", "-e", f"{before}^{{commit}}").returncode else False)
    if prior_timeline and not timeline:
        raise Error("The push removes the previously adopted continuous changelog")
    if ref != f"refs/heads/{branch}" and not timeline:
        return {"ok": True, "status": "skipped", "event": "push"}, ""
    if event.get("forced"):
        raise Error("GitHub reported a forced push. Review the rewritten history and changelog references.")
    sequence = history(root, rules, at=head)
    if timeline and before and before not in sequence:
        revision(root, before)
        if query(root, "merge-base", "--is-ancestor", before, head).returncode:
            raise Error("The previous push tip is not an ancestor of the new tip")
        report = changelog.scan(project, rules, at=head)
        shas = output(root, "rev-list", "--reverse", head, "^" + before).splitlines()
    else:
        report = changelog.scan(project, rules, at=head, before=before)
        start = max(boundary(sequence, before), boundary(sequence, rules.data["changelog"]["start_after"]))
        shas = sequence[start:]
    messages = validate_items(root, rules, shas)
    report["branch"] = ref.removeprefix("refs/heads/")
    from .git_sessions import session_issues

    if report["ok"] and (problems := session_issues(project, rules, head)):
        report["ok"] = False
        report["issues"].extend(problems)
    ok = messages["ok"] and (report["ok"] if timeline else acceptable_coverage(report, rules))
    return {"ok": ok, "status": "complete" if report["ok"] else "changelog-incomplete", "event": "push",
            "commits": messages, "coverage": report, "before": before, "after": head}, changelog.prompt(project, rules, report)


def github_event(project: Project, rules: Policy, event_path, report_dir: str, *,
                 event_name: str | None = None, event_ref: str | None = None) -> dict:
    try:
        raw = read_json(event_path)
        result, prompt = analyze_event(project, rules, raw, event_name=event_name, event_ref=event_ref)
    except (Error, KeyError, TypeError, AttributeError) as exc:
        message = str(exc) if isinstance(exc, Error) else "Invalid GitHub event structure"
        result = {"ok": False, "status": "history-or-event-error", "error": message}
        prompt = ""
    path = Path(report_dir)
    if path.is_absolute():
        if linked(path) or not path.is_dir() or any(path.iterdir()):
            raise Error("An absolute report directory must be an existing, empty, regular directory")
        directory = path.resolve()
    else:
        directory = project.path(report_dir)
    if not prompt:
        prompt = "# Changelog\n\nAucun lot produit. Consulter git-report.json pour le statut.\n"
    for name, contents in {"git-report.json": json_text(result), "changelog-prompt.md": prompt}.items():
        atomic_write(scoped(directory, name), contents)
    return result
