"""CLI routing for the Git, changelog and release standard."""

import os
from pathlib import Path

from . import audit, changelog, changelog_merge, changelog_migration, changelog_record, git_standard as git, release, release_ledger, release_manager, versions
from . import git_sessions
from .core import Error, Project, portable


def agent_option(parser):
    parser.add_argument("--agent", choices=("codex", "hermes"), default="codex")


def register(commands, action):
    group = action(commands, "git", "validate Git conventions and manage the local hook").add_subparsers(
        dest="operation", required=True)
    action(group, "status", "show configured branch, commit coverage and hook state")
    git_sessions.register(group, action)
    validate = action(group, "validate", "validate a proposed message or a committed range")
    validate.add_argument("--message-file", type=Path)
    validate.add_argument("--hook", action="store_true", help="use Git's actual hook context")
    validate.add_argument("--base", help="exclusive first-parent reference")
    validate.add_argument("--head", help="inclusive commit reference")
    hooks = action(group, "hooks", "manage the commit-msg hook").add_subparsers(dest="hook_operation", required=True)
    action(hooks, "install", "install the project hook explicitly", plan=True).add_argument("--pre-push", action="store_true")
    action(hooks, "uninstall", "remove the DevBlueprint hook", plan=True).add_argument("--pre-push", action="store_true")
    draft = action(group, "commit-message", "compose and validate an explicit message")
    draft.add_argument("--type", required=True)
    draft.add_argument("--scope")
    draft.add_argument("--emoji")
    draft.add_argument("--description", required=True)
    draft.add_argument("--breaking", action="store_true")
    draft.add_argument("--breaking-note")
    draft.add_argument("--conventional", action="store_true", help="omit the validated Gitmoji prefix for external tools")
    ci = action(group, "ci", "check a GitHub push or pull-request event")
    ci.add_argument("--event-file", type=Path, required=True)
    ci.add_argument("--output", default="artifacts/git")
    ci.add_argument("--event-name", choices=("push", "pull_request", "workflow_dispatch"))
    ci.add_argument("--event-ref")
    group = action(commands, "changelog", "check first-parent coverage and generate a prompt").add_subparsers(
        dest="operation", required=True)
    for name in ("status", "scan", "validate"):
        action(group, name, f"{name} first-parent changelog coverage")
    for name in ("prompt", "review-prompt", "draft"):
        prompt = action(group, name, "prepare bounded changelog context without running an AI")
        prompt.add_argument("--limit", type=int)
        prompt.add_argument("--from", dest="start")
        prompt.add_argument("--through")
        if name == "review-prompt":
            prompt.add_argument("--version")
        agent_option(prompt)
    action(group, "missing", "report uncovered first-parent commits")
    migrate = action(group, "migrate", "preview or adopt the structured changelog")
    migrate.add_argument("--apply", action="store_true")
    migrate.add_argument("--timeline", action="store_true", help="adopt continuous, branch-local history")
    for name, help_text in (("normalize-references", "normalize historical changelog references"),
                            ("normalize", "normalize historical changelog and navigation")):
        normalize = action(group, name, help_text)
        effect = normalize.add_mutually_exclusive_group()
        effect.add_argument("--apply", action="store_true", help="write the validated migration")
        effect.add_argument("--dry-run", action="store_true", help="preview without writing (default)")
        normalize.add_argument("--details", action="store_true", help="include the diff and diagnostics")
    generate = action(group, "generate", "render the changelog deterministically")
    generate.add_argument("--apply", action="store_true")
    merge = action(group, "merge", "preview or finalize consolidation without changing Git history")
    merge.add_argument("--source")
    merge.add_argument("--target")
    merge.add_argument("--commit")
    effect = merge.add_mutually_exclusive_group()
    effect.add_argument("--apply", action="store_true")
    effect.add_argument("--dry-run", action="store_true")
    merge.add_argument("--compact", action="store_true", help="return only the action status and actionable failures")
    record = action(group, "record", "validate semantic JSON and document a committed change")
    record.add_argument("--input", required=True, help="JSON file or - for standard input")
    record.add_argument("--commit", help="first-parent commit (default: HEAD)")
    display = record.add_mutually_exclusive_group()
    display.add_argument("--dry-run", action="store_true", help="preview the entry without modifying files")
    display.add_argument("--details", action="store_true", help="include whether files changed")
    action(group, "index", "read the changelog index as structured data")
    query = action(group, "query", "read a filtered changelog")
    for option in ("version", "series", "module", "type", "openspec", "after-version", "through-version"):
        query.add_argument(f"--{option}")
    for option in ("breaking", "migration", "since-stable"):
        query.add_argument(f"--{option}", action="store_true")
    query.add_argument("--limit", type=int, default=30)
    action(group, "diff", "show first-parent comparison commands for a commit").add_argument("commit")
    group = action(commands, "audit", "inspect independent audit evidence").add_subparsers(
        dest="operation", required=True)
    for name in ("status", "validate", "prompt", "correction-prompt"):
        sub = action(group, name, f"{name} audit evidence")
        sub.add_argument("--version")
        if name in ("prompt", "correction-prompt"):
            sub.add_argument("--scope", choices=audit.SCOPES, default="global")
            sub.add_argument("--path", help="optional project-relative focus")
            agent_option(sub)
        if name == "correction-prompt":
            sub.add_argument("review_id")
    group = action(commands, "release", "inspect release readiness without publishing").add_subparsers(
        dest="operation", required=True)
    for name in ("status", "plan", "check"):
        sub = action(group, name, f"{name} release readiness")
        sub.add_argument("--ack", choices=release.ACKNOWLEDGEMENTS, action="append", default=[])
        sub.add_argument("--version", help="target for the pre-version check")
    inventory = action(group, "versions", "list the declared, historical and locally tagged versions")
    inventory.add_argument("--prereleases", action="store_true")
    reconcile = action(group, "reconcile", "check consistency of the local release lifecycle")
    reconcile.add_argument("--version", help="also evaluate qualification of this candidate")
    reconcile.add_argument("--ack", choices=release.ACKNOWLEDGEMENTS, action="append", default=[])
    deployment = action(group, "record-deployment", "record deployment independently of publication")
    deployment.add_argument("--version", required=True)
    deployment.add_argument("--environment", required=True)
    deployment.add_argument("--evidence", required=True)
    deployment.add_argument("--commit", help="full commit ID, if established")
    deployment.add_argument("--date", help="known deployment date (YYYY-MM-DD)")
    deployment.add_argument("--apply", action="store_true")
    publication = action(group, "record-publication", "reconcile an already published release (never publishes)")
    publication.add_argument("--version", required=True)
    publication.add_argument("--date", required=True, help="attested publication date (YYYY-MM-DD)")
    publication.add_argument("--url", required=True, help="operator-verified HTTPS publication receipt")
    publication.add_argument("--ack", choices=release.ACKNOWLEDGEMENTS, action="append", default=[])
    publication.add_argument("--apply", action="store_true")
    action(group, "semver", "validate a SemVer value").add_argument("value")
    compare = action(group, "compare", "compare two versions by SemVer precedence")
    compare.add_argument("left")
    compare.add_argument("right")
    suggest = action(group, "suggest", "propose a version and audit requirements")
    suggest.add_argument("--feature", action="append", default=[], help="unnumbered roadmap feature, repeatable")
    suggest.add_argument("--channel", choices=("alpha", "beta", "rc"))
    suggest.add_argument("--kind", choices=("patch", "minor", "major"))
    notes = action(group, "notes", "render notes for a release ledger record")
    notes.add_argument("version")
    notes.add_argument("--consolidated", action="store_true")
    for name in ("prepare", "audit", "finalize", "verify"):
        sub = action(group, name, f"{name} a local release candidate")
        sub.add_argument("--version", required=True)
        sub.add_argument("--ack", choices=release.ACKNOWLEDGEMENTS, action="append", default=[])
        if name == "prepare":
            modes = sub.add_mutually_exclusive_group()
            modes.add_argument("--dry-run", action="store_true", help="explicitly request the default read-only preview")
            modes.add_argument("--apply", action="store_true", help="write the local draft and generated changelog")
            sub.add_argument("--summary", action="append", default=[], help="one summary line, repeat up to five times")
            sub.add_argument("--milestone")
            sub.add_argument("--feature", action="append", default=[], help="unnumbered roadmap feature, repeatable")
            sub.add_argument("--compatibility", choices=("compatible", "breaking", "unknown"))
        if name == "finalize":
            sub.add_argument("--create-tag", action="store_true", help="explicitly authorize creation of the local tag")
    sub = action(group, "prompt", "generate a pre-version audit and release prompt")
    sub.add_argument("--version", required=True)
    agent_option(sub)


def generated_prompt(arguments, content: str) -> str | dict:
    return {"prompt": content} if arguments.json else content


def execute(arguments, project: Project) -> dict | str:
    operation = arguments.operation
    if arguments.command == "release" and operation in {"semver", "compare"}:
        if operation == "semver":
            return {"ok": True, "version": str(versions.require(arguments.value))}
        return {"ok": True, "comparison": versions.compare(versions.require(arguments.left),
                                                            versions.require(arguments.right))}
    rules = git.policy(project)
    root = git.repo(project)
    if arguments.command == "git":
        if operation == "session":
            return git_sessions.session(arguments, project, rules)
        if operation == "after-commit":
            return git_sessions.after_commit(arguments, project, rules)
        if operation == "before-commit":
            return git_sessions.before_commit(project, rules, arguments.message_file)
        if operation == "before-push":
            return git_sessions.before_push(project, arguments.head)
    if arguments.command == "release":
        if operation == "prompt":
            return generated_prompt(arguments, release.prompt(project, rules, arguments.version, arguments.agent))
        if operation == "versions":
            return release_manager.inventory(project, rules, prereleases=arguments.prereleases)
        if operation == "reconcile":
            state = release_manager.inventory(project, rules, prereleases=True)
            data = release_ledger.load(project)
            if data and data.get("timeline"):
                state["issues"] = release_manager.metadata_issues(project, rules, data, release_manager.sequence(project, rules))
            if arguments.version:
                tag = next((item["commit"] for item in state["tagged"]
                            if item["version"] == arguments.version and item["version_matches"]), None)
                state["qualification"] = release.qualification(project, rules, arguments.version,
                                                               set(arguments.ack), tagged_at=tag)
            return state | {"ok": not state["issues"]}
        if operation == "record-deployment":
            return release_manager.record_deployment(project, rules, arguments.version,
                                                     environment=arguments.environment, evidence=arguments.evidence,
                                                     commit=arguments.commit, date=arguments.date, apply=arguments.apply)
        if operation == "record-publication":
            return release.record_publication(project, rules, arguments.version, set(arguments.ack),
                                              date=arguments.date, url=arguments.url, apply=arguments.apply)
        if operation == "suggest":
            return release_manager.proposal(project, rules, channel=arguments.channel, requested=arguments.kind,
                                            features=arguments.feature)
        if operation == "notes":
            return generated_prompt(arguments, release_manager.notes(project, rules, arguments.version,
                                                                      consolidated=arguments.consolidated))
        if operation == "verify":
            return release.verify(project, rules, arguments.version)
        acknowledgements = set(arguments.ack)
        if operation == "finalize":
            return release.finalize(project, rules, acknowledgements, arguments.version, create_tag=arguments.create_tag)
        draft = None
        if operation == "prepare" and (arguments.apply or arguments.summary or arguments.milestone
                                       or arguments.compatibility or arguments.feature):
            preview = release_manager.prepare_draft(project, rules, arguments.version, summary=arguments.summary,
                                                    milestone=arguments.milestone, compatibility=arguments.compatibility,
                                                    apply=arguments.apply, features=arguments.feature,
                                                    approved="approval" in acknowledgements)
            if arguments.apply:
                return preview
            draft = preview["record"]
        result = release.release(project, rules, acknowledgements, check=operation == "check",
                                 target=arguments.version, draft=draft)
        if draft is not None:
            result["draft"] = draft
        if operation in {"prepare", "audit"}:
            return result | {"dry_run": True}
        return result
    if arguments.command == "audit":
        report = changelog.scan(project, rules)
        sequence = git.history(root, rules, at=report["head"]) if report["head"] else []
        target = arguments.version
        if target is None and operation in ("status", "validate"):
            target = report["version"]
        if target is not None and not changelog.semver(target):
            raise Error("Target version must be valid Semantic Versioning")
        audits = audit.status(project, rules, sequence, target)
        if operation in ("prompt", "correction-prompt"):
            subject = portable(arguments.path) if arguments.path else None
            if subject:
                project.path(subject)
            content = audit.prompt(project, rules, report, audits, scope=arguments.scope, agent=arguments.agent,
                                   subject=subject, correction=getattr(arguments, "review_id", None))
            return generated_prompt(arguments, content)
        return audits if operation == "validate" else audits | {"ok": True, "valid": audits["ok"]}
    if arguments.command == "changelog":
        if operation == "record":
            return changelog_record.record(project, rules, input_path=arguments.input, commit_ref=arguments.commit,
                                           preview=arguments.dry_run, details=arguments.details)
        if operation == "merge":
            result = changelog_merge.consolidate(project, rules, source=arguments.source, target=arguments.target,
                                                 commit=arguments.commit, apply=arguments.apply)
            if arguments.compact:
                compact = {key: result[key] for key in ("ok", "merge_commit", "changed", "would_change", "missing", "issues", "warnings")
                           if key in result and (key in {"ok", "changed", "would_change"} or result[key])}
                return compact | ({"commits": len(result["commits"]), "duplicate_lines": result["duplicate_lines"]}
                                  if result["ok"] and not arguments.apply else {})
            return result
        if operation == "migrate":
            return release_ledger.migrate(project, rules, release_manager.sequence(project, rules, worktree=True),
                                          apply=arguments.apply, timeline=arguments.timeline)
        if operation in {"normalize", "normalize-references"}:
            return changelog_migration.normalize_references(project, rules, apply=arguments.apply,
                                                            details=arguments.details, full=operation == "normalize")
        if operation in {"generate", "index"}:
            return release_manager.changelog_view(project, rules, apply=getattr(arguments, "apply", False),
                                                  index_only=operation == "index")
        if operation == "query":
            return release_manager.query_entries(project, rules, version=arguments.version, series=arguments.series,
                                                 module=arguments.module, kind=arguments.type, openspec=arguments.openspec,
                                                 breaking=arguments.breaking, migration=arguments.migration,
                                                 since_stable=arguments.since_stable, limit=arguments.limit,
                                                 after_version=arguments.after_version,
                                                 through_version=arguments.through_version)
        if operation == "diff":
            git.require_full_history(root)
            return changelog.details(project, rules, git.commit(root, git.revision(root, arguments.commit)))
        report = changelog.scan(project, rules, worktree=True)
        if operation in ("prompt", "review-prompt", "draft"):
            review = operation == "review-prompt"
            items = changelog.select_items(
                report, review=review, start=git.revision(root, arguments.start) if arguments.start else None,
                end=git.revision(root, arguments.through) if arguments.through else None,
                version_target=getattr(arguments, "version", None),
            )
            content = changelog.prompt(project, rules, report, arguments.limit, agent=arguments.agent,
                                       review=review, draft=operation == "draft", items=items)
            return generated_prompt(arguments, content)
        if operation == "missing":
            return {key: report[key] for key in ("ok", "head", "missing", "issues", "warnings")}
        if operation == "status":
            return {key: value for key, value in report.items()
                    if key not in ("integrated", "missing", "exempt", "documented")} | {
                "missing_count": len(report["missing"]), "exempt_count": len(report["exempt"]),
            }
        return report
    if operation == "hooks":
        return git.hook_action(project, arguments.hook_operation, plan=arguments.plan, pre_push=arguments.pre_push)
    if operation == "ci":
        return release.github_event(project, rules, arguments.event_file, arguments.output,
                                    event_name=arguments.event_name, event_ref=arguments.event_ref)
    if operation == "status":
        sequence = [] if git.empty_main(root, rules) else git.history(root, rules)
        first = git.boundary(sequence, rules.data["changelog"]["start_after"])
        custom = git.query(root, "config", "--get", "core.hooksPath").returncode == 0
        hook = "custom" if custom else "missing"
        if not custom:
            common = Path(git.output(root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())
            path = common / "hooks" / "commit-msg"
            if git.linked(path):
                hook = "custom"
            elif path.is_file():
                hook = "installed" if path.read_bytes() == git.HOOK else "custom"
        return {"ok": True, "head": sequence[-1] if sequence else None, "branch": rules.data["main_branch"],
                "start_after": rules.data["changelog"]["start_after"], "commit_msg_hook": hook,
                "validation": git.validate_items(root, rules, sequence[first:])}
    if operation == "commit-message":
        allowed = rules.data["types"].get(arguments.type)
        if not allowed:
            raise Error("Unconfigured commit type")
        if any("\n" in value or "\r" in value for value in (
            arguments.description, arguments.scope or "", arguments.breaking_note or "",
        )):
            raise Error("Commit message inputs must be single lines")
        scope = f"({arguments.scope})" if arguments.scope else ""
        breaking = arguments.breaking or bool(arguments.breaking_note)
        bang = "!" if arguments.breaking or breaking and rules.data.get("breaking_gitmoji") else ""
        glyph = rules.emoji("boom" if breaking and rules.data.get("breaking_gitmoji") else allowed[0])
        message = f"{arguments.emoji or glyph} {arguments.type}{scope}{bang}: {arguments.description}"
        footer = []
        if arguments.breaking_note:
            footer.append(f"BREAKING CHANGE: {arguments.breaking_note}")
        if footer:
            message += "\n\n" + "\n".join(footer)
        result = git.message_result(rules, message)
        if not result["ok"]:
            return result
        if arguments.conventional:
            message = message.partition(" ")[2]
        return result | {"message": message} if arguments.json else message
    if arguments.message_file:
        if arguments.base or arguments.head:
            raise Error("A message file cannot be combined with Git history bounds")
        result = git.validate_text(root, rules, arguments.message_file, hook=arguments.hook)
        if arguments.hook and result["ok"]:
            from .document_links import staged_issues

            if git_sessions.read_session(project):
                return git_sessions.before_commit(project, rules, arguments.message_file, hook=True,
                                                  index=os.environ.get("GIT_INDEX_FILE"))
            if issues := staged_issues(project, os.environ.get("GIT_INDEX_FILE")):
                result = result | {"ok": False, "unresolved_references": len(issues), "reference_issues": issues[:10]}
        return result
    if arguments.hook:
        raise Error("Hook context requires a message file")
    head = git.revision(root, arguments.head) if arguments.head else None
    sequence = [] if head is None and git.empty_main(root, rules) else git.history(root, rules, at=head)
    first = git.boundary(sequence, rules.data["changelog"]["start_after"])
    if arguments.base:
        first = max(first, git.boundary(sequence, git.revision(root, arguments.base)))
    return git.validate_items(root, rules, sequence[first:])
