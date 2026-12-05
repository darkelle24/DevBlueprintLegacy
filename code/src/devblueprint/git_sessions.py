"""Commit session state and deterministic end-of-session maintenance."""

import json
import re
import tempfile
from collections import defaultdict
from contextlib import contextmanager, nullcontext
from hashlib import sha256
from pathlib import Path, PurePosixPath

from . import changelog, changelog_archives, changelog_merge, changelog_record
from . import doc_network, document_links, document_naming, modules, reference_paths
from . import git_standard as git, release_ledger
from .core import Error, Project, atomic_write, git as run_git, json_text
from .distribution import apply_changes, current_bytes


KIND = "Blueprint-Commit-Kind"
CHANGELOG_FOR = "Blueprint-Changelog-For"
MAINTENANCE_FOR = "Blueprint-Maintenance-For"
SESSION_BASE = "Blueprint-Session-Base"
EMPTY = "initial"
STAGES = ("naming", "references", "documentation", "changelog", "modules", "validation")


def trailers(item):
    values = defaultdict(list)
    for line in git.message_trailers(item.message):
        key, _, value = line.partition(":")
        values[key.casefold()].append(value.strip())
    return values


def technical(item):
    values = trailers(item)
    if not any(key.casefold() in values for key in (KIND, CHANGELOG_FOR, MAINTENANCE_FOR, SESSION_BASE)):
        return None
    kinds = values[KIND.casefold()]
    return kinds[0] if kinds in (["changelog"], ["maintenance"]) and len(item.parents) == 1 else "invalid"


def changelog_target(project, rules, item):
    values = trailers(item)
    target = values[CHANGELOG_FOR.casefold()]
    if (technical(item) != "changelog" or target != [item.parents[0]] or values[MAINTENANCE_FOR.casefold()]
            or len(values[SESSION_BASE.casefold()]) > 1):
        return None
    parent = item.parents[0]
    functional = git.commit(project.root, parent)
    if technical(functional) is not None:
        return None
    if not git.committed_message(project.root, rules, item)["ok"]:
        return None
    ledger_path = release_ledger.source_path(project)
    main = rules.data["changelog"]["path"]
    touched = git.changed(project.root, item)
    if ledger_path not in touched or any(name not in {main, ledger_path, changelog_archives.INDEX}
                                         and not re.fullmatch(r"changelog/CHANGELOG-V[0-9]+\.md", name)
                                         for name in touched):
        return None
    before = release_ledger.load(project, parent)
    after = release_ledger.load(project, item.sha)
    if before is None or after is None or parent in before["entries"] or parent not in after["entries"]:
        return None
    if before != (after | {"entries": before["entries"]}) or any(
        after["entries"].get(key) != row for key, row in before["entries"].items()
    ):
        return None
    introduced = after["entries"].keys() - before["entries"].keys() - {parent}
    if len(functional.parents) > 1:
        integrated = set(run_git(project.root, "rev-list", parent, "^" + functional.parents[0]).splitlines()) - {parent}
        if (not introduced <= integrated
                or not changelog_merge.provenance_matches(project, rules, parent, after["entries"][parent], after["entries"])):
            return None
    elif introduced:
        return None
    positions = release_ledger.positions(git.history(project.root, rules, at=item.sha))
    rendered = release_ledger.render_history(project, rules, after, positions, at=item.sha)
    views, _ = changelog_archives.render(project, rules, after, positions, rendered, at=item.sha)
    if touched - {ledger_path} - views.keys() or any(
        changelog.snapshot(project.root, item.sha, path) != text for path, text in views.items()
    ):
        return None
    return parent


def branch(project):
    return run_git(project.root, "symbolic-ref", "-q", "HEAD")


def session_file(project, ref=None):
    directory = Path(run_git(project.root, "rev-parse", "--absolute-git-dir")).resolve()
    if ref is None:
        return directory / "blueprint-commit-session.json"
    # Ref names can contain slashes or differ only by case.
    key = sha256(ref.encode("utf-8")).hexdigest()
    return directory / "blueprint-commit-sessions" / f"{key}.json"


def read_session(project):
    current = git.query(project.root, "symbolic-ref", "-q", "HEAD")
    if current.returncode == 1:  # Detached HEAD has no branch session.
        return None
    if current.returncode:
        raise Error("Could not determine the current branch for the commit session")
    ref = current.stdout.strip()
    target = session_file(project, ref)
    legacy = not target.is_file()
    if legacy:
        target = session_file(project)
    if not target.is_file():
        return None
    try:
        data = json.loads(target.read_bytes())
        owner = data["branch"]
        if legacy and isinstance(owner, str) and owner.startswith("refs/heads/") and owner != ref:
            return None
        if (data["schema_version"] != 1 or owner != ref
                or not isinstance(data["expected"], int) or data["expected"] < 1
                or (data["base"] is not None and not git.SHA.fullmatch(data["base"]))):
            raise ValueError
    except (ValueError, KeyError, TypeError):
        raise Error("The commit session is invalid or belongs to another branch") from None
    return data


def write_session(project, state):
    atomic_write(session_file(project, state["branch"]), json_text(state))


def commit_range(project, base, head):
    if head is None:
        if base:
            raise Error("The session base is no longer reachable")
        return []
    arguments = [head, "^" + base] if base else [head]
    shas = run_git(project.root, "rev-list", "--first-parent", "--reverse", *arguments).splitlines()
    previous = git.commit(project.root, shas[0]).parents if shas else ()
    if shas and (previous[0] if previous else None) != base or not shas and head != base:
        raise Error("The session base is outside the first-parent history")
    return shas


def collect(project, rules, base, head):
    pairs = []
    terminal = None
    for sha in commit_range(project, base, head):
        item = git.commit(project.root, sha)
        kind = technical(item)
        if terminal:
            raise Error("A maintenance commit must be terminal within its session")
        if kind == "maintenance":
            values = trailers(item)
            targets = [row["commit"] for row in pairs]
            if (not targets or any("changelog" not in row for row in pairs)
                    or values[MAINTENANCE_FOR.casefold()] != targets
                    or values[SESSION_BASE.casefold()] != [base or EMPTY]
                    or values[CHANGELOG_FOR.casefold()]):
                raise Error("Invalid maintenance commit association")
            terminal = sha
        elif kind == "changelog":
            if (not pairs or "changelog" in pairs[-1] or changelog_target(project, rules, item) != pairs[-1]["commit"]):
                raise Error("Invalid changelog commit or functional commit association")
            associated = trailers(item)[SESSION_BASE.casefold()]
            if associated and associated != [base or EMPTY]:
                raise Error("The changelog commit belongs to another session")
            pairs[-1]["changelog"] = sha
        elif kind == "invalid" or pairs and "changelog" not in pairs[-1]:
            raise Error("Each functional commit must be immediately followed by its changelog commit")
        else:
            pairs.append({"commit": sha})
    return pairs, terminal


def combined_rows(project, shas):
    """Follow intermediate paths across commits without reading unrelated history."""
    paths = {}
    changes = {}
    for sha in shas:
        item = git.commit(project.root, sha)
        if item.parents:
            rows = list(reference_paths.diff(project, item.parents[0], sha))
        else:
            _, _, rows = reference_paths.selected(project, sha, 1, reference_paths.head_at(project))
        transitions = {row.old: row.new for row in rows if row.kind in {"R", "D"}}
        for origin, target in list(paths.items()):
            if target in transitions:
                paths[origin] = transitions[target]
        for old, new in transitions.items():
            if old in paths and paths[old] != new and paths[old] is not None:
                raise Error(f"A changed path was reused during the session: {old}")
            paths[old] = new
        for row in rows:
            if row.kind in {"A", "M"}:
                if row.kind == "A" and row.new in paths and paths[row.new] != row.new:
                    raise Error(f"A changed path was reused during the session: {row.new}")
                changes[row.new] = row
            elif row.old in changes:
                del changes[row.old]
    return [*changes.values(), *(reference_paths.Operation("R" if new else "D", old, new)
                                  for old, new in paths.items() if old != new)]


def prepare(project, *, mode, shas, base, apply, installation_project=None, selected_commit=None):
    names = document_naming.inventory(project)
    rows = combined_rows(project, shas)
    selected = None if mode == "global" else {row.new for row in rows if row.new}
    subsequent = []
    if selected_commit and selected_commit != reference_paths.head_at(project):
        subsequent = [row for row in reference_paths.changed(project, selected_commit)
                      if row.old in selected and row.kind in {"R", "D"}]
        selected = (selected - {row.old for row in subsequent}) | {row.new for row in subsequent if row.new}
    moves, issues = document_naming.plan(project, names, selected)
    if issues:
        return {"ok": False, "status": "invalid-names", "issues": issues}
    report = document_naming.repair(project, names, moves, apply=apply, rows=rows, baseline=base,
                                    all_files=mode == "global", historic=mode == "global" and not shas,
                                    subsequent=subsequent, selected_commit=selected_commit)
    if not report["ok"]:
        return report | {"status": "unresolved-references"}
    paths = None if selected is None else selected | set(report["files"])
    module_reports = modules.maintenance(project, mode, paths=paths, apply=apply,
                                         installation_project=installation_project)
    if module_reports:
        report["modules"] = module_reports
    if apply and any(item["required"] and not item["ok"] for item in module_reports):
        return report | {"ok": False, "status": "module-maintenance-failed"}
    if apply:
        current = document_naming.inventory(project)
        remaining, invalid = document_naming.plan(project, current, selected=None if selected is None else
                                                  {document_naming.relocate(path, moves) for path in selected})
        network = doc_network.maintain(doc_network.Network(project), "sync", check_only=True)
        if remaining or invalid or not network["ok"]:
            return report | {"ok": False, "status": "maintenance-did-not-converge",
                             "issues": invalid or network["issues"]}
    return report


@contextmanager
def snapshot(project, commit):
    with tempfile.TemporaryDirectory(prefix="blueprint-git-") as directory:
        workspace = Path(directory) / "project"
        hooks = Path(directory) / "hooks"
        hooks.mkdir()
        run_git(project.root, "clone", "--shared", "--no-checkout", "--quiet", "--", str(project.root), str(workspace))
        run_git(workspace, "config", "core.hooksPath", str(hooks))
        run_git(workspace, "config", "core.autocrlf", "false")
        origin = git.query(project.root, "config", "--get", "remote.origin.url")
        if origin.returncode == 0:
            run_git(workspace, "remote", "set-url", "origin", origin.stdout.strip())
        else:
            run_git(workspace, "remote", "remove", "origin")
        run_git(workspace, "checkout", "--detach", "--quiet", commit)
        yield Project.load(workspace, exact=True)


def dirty_files(project):
    status = run_git(project.root, "-c", "core.ignorecase=false", "status", "--porcelain=v1",
                     "--no-renames", "--untracked-files=all", "-z")
    paths = {entry[3:] for entry in status.split("\0") if entry}
    # The stat cache on a case-insensitive filesystem can still consider
    # the old path present after a case-only rename.
    if paths:
        keys = {document_naming.portable_key(path) for path in paths}
        paths.update(path for path in reference_paths.entries(project, "--cached")
                     if document_naming.portable_key(path) in keys)
    return paths


def expected_blobs(project, paths, names=None):
    names = document_naming.inventory(project) if names is None else names
    present = sorted(names.intersection(paths))
    result = {path: None for path in paths}
    if present:
        hashes = git.query(project.root, "hash-object", "--stdin-paths", stdin="\n".join(present) + "\n")
        oids = hashes.stdout.splitlines()
        if hashes.returncode or len(oids) != len(present):
            raise Error("Could not verify the maintenance file contents")
        result.update(zip(present, oids))
    return result


def tree_entries(project, rev):
    entries = run_git(project.root, "ls-tree", "-r", "-z", rev)
    return {path: (mode, oid) for entry in filter(None, entries.split("\0"))
            for attributes, _, path in [entry.partition("\t")] for mode, _, oid in [attributes.split()]}


def index_entries(project, index=None):
    entries = run_git(project.root, "ls-files", "--stage", "-z", index=index)
    return {path: (mode, oid, stage) for entry in filter(None, entries.split("\0"))
            for attributes, _, path in [entry.partition("\t")] for mode, oid, stage in [attributes.split()]}


def publish_maintenance(project, candidate, head, files):
    """Apply only the changes derived in the isolated committed checkout."""
    if git.revision(project.root, "HEAD") != head:
        raise Error("HEAD changed while maintenance was running")
    staged = run_git(project.root, "diff", "--cached", "--name-only", "--no-renames", "-z").split("\0")
    keys = {document_naming.portable_key(path) for path in files}
    if any(document_naming.portable_key(path) in keys for path in staged):
        raise Error("Previously staged changes overlap the maintenance plan")

    actual = document_naming.inventory(project)
    desired = document_naming.inventory(candidate)
    original = tree_entries(project, head)
    removals = {name for name in files if name in original and name not in desired}
    removed_by_key = {document_naming.portable_key(name): name for name in removals}
    actual_by_key = {document_naming.portable_key(name): name for name in actual}
    aliases = {}
    pending = {}
    actual_blobs = expected_blobs(project, files, actual)
    for path in sorted(files & desired):
        old = removed_by_key.get(document_naming.portable_key(path))
        after = candidate.require(path).read_bytes()
        if path not in actual and (alternative := actual_by_key.get(document_naming.portable_key(path))):
            if alternative != old:
                raise Error(f"Local name collision with the maintenance plan: {path}")
            aliases[path] = alternative
        before = current_bytes(project, path if path not in aliases else old)
        if path not in actual and path not in aliases and before is not None:
            raise Error(f"Local name collision with the maintenance plan: {path}")
        if before != after:
            source = old or path
            if actual_blobs.get(source) != original.get(source, (None, None))[1]:
                raise Error(f"Local changes overlap the maintenance plan: {path}")
            pending[path] = before, after
    for path in sorted(removals - set(aliases.values())):
        if path not in actual:
            continue
        before = current_bytes(project, path)
        if before is None or actual_blobs[path] != original[path][1]:
            raise Error(f"Local changes overlap the maintenance plan: {path}")
        pending[path] = before, None

    completed = []
    try:
        for path, old in aliases.items():
            document_naming.move_file(project.path(old), project.path(path))
            completed.append((old, path))
        apply_changes(project, pending)
    except (Error, OSError):
        for old, path in reversed(completed):
            document_naming.move_file(project.path(path), project.path(old))
        raise
    roadmap = PurePosixPath(project.logical("documentation"), "roadmap")
    parents = {parent for path in removals for parent in PurePosixPath(path).parents
               if parent != roadmap and parent.is_relative_to(roadmap)}
    for directory in sorted(parents, key=lambda value: len(value.parts), reverse=True):
        try:
            project.path(str(directory)).rmdir()
        except OSError:
            continue


def terminal_valid(project, rules, item):
    values = trailers(item)
    base = values[SESSION_BASE.casefold()]
    if (technical(item) != "maintenance" or len(base) != 1
            or base[0] != EMPTY and not git.SHA.fullmatch(base[0])
            or not git.committed_message(project.root, rules, item)["ok"]):
        return False
    boundary = None if base[0] == EMPTY else base[0]
    try:
        pairs, terminal = collect(project, rules, boundary, item.sha)
        if terminal != item.sha:
            return False
        with snapshot(project, item.parents[0]) as candidate:
            shas = commit_range(candidate, boundary, item.parents[0])
            mode = "targeted" if len(pairs) == 1 else "global"
            report = prepare(candidate, mode=mode, shas=shas, base=boundary, apply=True, installation_project=project)
            paths = dirty_files(candidate)
            if not report["ok"] or not paths or paths != git.changed(project.root, item):
                return False
            tree = tree_entries(project, item.sha)
            index = index_entries(candidate)
            for path, oid in expected_blobs(candidate, paths).items():
                expected = tree.get(path)
                if oid:
                    mode = index.get(path, ("100644", None, None))[0]
                    if expected != (mode, oid):
                        return False
                elif expected:
                    return False
            return True
    except (Error, OSError):
        return False


def maintenance_message(pairs, base):
    lines = ["🔧 chore(maintenance): synchronize project documentation", "", f"{KIND}: maintenance",
             f"{SESSION_BASE}: {base or EMPTY}"]
    return "\n".join([*lines, *(f"{MAINTENANCE_FOR}: {row['commit']}" for row in pairs)])


def after_commit(arguments, project, rules):
    if arguments.list:
        return {"ok": True, "operations": list(STAGES)}
    with project.project_lock() if not arguments.dry_run else nullcontext():
        state = read_session(project)
        head = git.revision(project.root, "HEAD", empty=True)
        if arguments.commit or arguments.all:
            if state is not None:
                raise Error("Finish the current session before running standalone maintenance")
            if not head:
                return {"ok": True, "status": "no-functional-commits"}
            if arguments.commit:
                sha, base, _ = reference_paths.selected(project, arguments.commit, 1, head)
                shas = [sha]
                mode = "targeted"
            else:
                shas, base, mode = [], head, "global"
            pairs = []
        else:
            if state is None:
                if head and technical(git.commit(project.root, head)) == "maintenance":
                    valid = terminal_valid(project, rules, git.commit(project.root, head))
                    return {"ok": valid, "status": "already-complete" if valid else "invalid-maintenance"}
                return {"ok": True, "status": "no-active-session"}
            base = state["base"]
            pairs, terminal = collect(project, rules, base, head)
            if terminal or "completed_head" in state and state["completed_head"] == head:
                valid = not terminal or terminal_valid(project, rules, git.commit(project.root, terminal))
                return {"ok": valid, "status": "already-complete" if valid else "invalid-maintenance",
                        "functional_commits": pairs, "maintenance_commit": terminal}
            if "prepared_head" in state and state["prepared_head"] == head and not arguments.dry_run:
                if expected_blobs(project, state["prepared_entries"]) == state["prepared_entries"]:
                    return state["report"]
            if not pairs:
                return {"ok": True, "status": "no-functional-commits"}
            if len(pairs) != state["expected"] or any("changelog" not in pair for pair in pairs):
                return {"ok": False, "status": "session-incomplete", "functional_commits": pairs}
            shas = commit_range(project, base, head)
            mode = "targeted" if len(pairs) == 1 else "global"
        with snapshot(project, head) as candidate:
            report = prepare(candidate, mode=mode, shas=shas, base=base, apply=not arguments.dry_run,
                             installation_project=project, selected_commit=shas[0] if arguments.commit else None)
            if report["ok"] and not arguments.dry_run:
                files = sorted(dirty_files(candidate))
                proof = expected_blobs(candidate, files)
                publish_maintenance(project, candidate, head, set(files))
            else:
                files = report.get("files", [])
                proof = {}
        if not report["ok"]:
            return report
        result = report | {"status": "preview" if arguments.dry_run else "maintenance-required" if files else "complete",
                           "maintenance_mode": mode, "functional_commits": pairs, "files": files}
        added_spellings = {document_naming.portable_key(path) for path, oid in proof.items() if oid}
        case_changes = [path for path, oid in proof.items() if not oid
                        and document_naming.portable_key(path) in added_spellings]
        if case_changes:
            result["index_removals"] = case_changes
        if pairs and files:
            result["suggested_commit_message"] = maintenance_message(pairs, base)
        if not arguments.verbose:
            result["issues"] = result["issues"][:10]
        if state and not arguments.dry_run:
            if files:
                state.update(prepared_head=head, prepared_entries=proof, report=result)
            else:
                state["completed_head"] = head
            write_session(project, state)
        return result


def session(arguments, project, rules):
    head = git.revision(project.root, "HEAD", empty=True)
    if arguments.session_action == "finish":
        arguments.commit = None
        arguments.all = arguments.list = False
        return after_commit(arguments, project, rules)
    if arguments.session_action == "start":
        if arguments.count < 1:
            raise Error("A session must plan at least one functional commit")
        if arguments.agent_id and arguments.agent_id in arguments.developer_id:
            raise Error("The commit agent must be distinct from the agents who developed the changes")
        with project.project_lock():
            if existing := read_session(project):
                pairs, terminal = collect(project, rules, existing["base"], head)
                done = ((terminal and terminal_valid(project, rules, git.commit(project.root, terminal)))
                        or "completed_head" in existing and existing["completed_head"] == head or not pairs)
                if not done:
                    raise Error("Finish the current session before starting another")
            state = {"schema_version": 1, "branch": branch(project), "base": head, "expected": arguments.count}
            if arguments.agent_id:
                state["commit_agent"] = arguments.agent_id
            write_session(project, state)
        return {"ok": True, "status": "started", "session_base": head, "planned": arguments.count}
    state = read_session(project)
    if state is None:
        if arguments.session_action == "status":
            return {"ok": True, "status": "no-active-session"}
        raise Error("No active commit session")
    pairs, terminal = collect(project, rules, state["base"], head)
    if arguments.session_action == "status":
        return {"ok": True, "session_base": state["base"], "planned": state["expected"], "functional_commits": pairs,
                "maintenance_commit": terminal,
                "status": "complete" if terminal or "completed_head" in state and state["completed_head"] == head else "in-progress"}
    if terminal or not pairs or "changelog" in pairs[-1] or len(pairs) > state["expected"]:
        raise Error("A single functional commit must be awaiting its immediate changelog")
    merge = len(git.commit(project.root, head).parents) > 1
    if not merge and not arguments.input:
        raise Error("Provide the semantic changelog input for this functional commit")
    if merge and arguments.input:
        raise Error("The existing merge consolidation derives its entry from the merged commits")
    payload = arguments.input
    if payload and payload != "-":
        payload = str(Path(payload).resolve())
    with project.project_lock(), snapshot(project, head) as candidate:
        candidate_rules = git.policy(candidate)
        if merge:
            outcome = changelog_merge.consolidate(candidate, candidate_rules, commit=head, apply=True, relocate_links=False)
        else:
            outcome = changelog_record.record(candidate, candidate_rules, input_path=payload,
                                              commit_ref=head, preview=False, details=False, relocate_links=False)
        if not outcome["ok"]:
            return outcome
        files = dirty_files(candidate)
        ledger = release_ledger.source_path(project)
        if ledger not in files or any(path not in {ledger, rules.data["changelog"]["path"], changelog_archives.INDEX}
                                      and not re.fullmatch(r"changelog/CHANGELOG-V[0-9]+\.md", path) for path in files):
            raise Error("Changelog generation produced changes outside the changelog and its views")
        pending = {}
        for path in sorted(files):
            before = current_bytes(project, path)
            after = candidate.require(path).read_bytes()
            committed = changelog.snapshot_bytes(project.root, head, path)
            if before == after:
                continue
            local = None if before is None else before.replace(b"\r\n", b"\n")
            baseline = None if committed is None else committed.replace(b"\r\n", b"\n")
            if local != baseline:
                raise Error(f"Local changes overlap the changelog: {path}")
            pending[path] = before, after
        if git.revision(project.root, "HEAD") != head or run_git(project.root, "ls-files", "--unmerged", "-z"):
            raise Error("Git changed while the changelog was being prepared")
        if files & set(run_git(project.root, "diff", "--cached", "--name-only", "-z").split("\0")):
            raise Error("Changelog paths must have no previously staged changes")
        apply_changes(project, pending)
    message = "\n".join(["📝 docs(changelog): document the functional commit", "", f"{KIND}: changelog",
                         f"{CHANGELOG_FOR}: {head}", f"{SESSION_BASE}: {state['base'] or EMPTY}"])
    return {"ok": True, "status": "recorded", "functional_commit": head, "files": sorted(files),
            "suggested_commit_message": message, "maintenance": "deferred_until_session_end"}


def before_commit(project, rules, message_file=None, *, hook=False, index=None):
    if message_file:
        result = git.validate_text(project.root, rules, message_file, hook=hook)
        if not result["ok"]:
            return result
    head = git.revision(project.root, "HEAD", empty=True)
    state = read_session(project)
    if not state:
        if hook:
            return {"ok": True}
        raise Error("Start a commit session before preparing a commit")
    pairs, terminal = collect(project, rules, state["base"], head)
    if terminal or "completed_head" in state and state["completed_head"] == head:
        raise Error("The commit session has finished")
    staged = set(run_git(project.root, "diff", "--cached", "--name-only", "--no-renames", "-z", index=index).split("\0"))
    staged.discard("")
    if not staged or any(reference_paths.private(path) for path in staged):
        raise Error("Stage a nonempty commit without credential paths")
    run_git(project.root, "diff", "--cached", "--check", index=index)
    kind = ("maintenance" if "prepared_head" in state and state["prepared_head"] == head else
            "changelog" if pairs and "changelog" not in pairs[-1] else "functional")
    if kind == "functional" and len(pairs) >= state["expected"]:
        raise Error("The planned functional commits are complete. Finish the session")
    if kind == "changelog":
        ledger = release_ledger.source_path(project)
        if ledger not in staged or any(path not in {ledger, rules.data["changelog"]["path"], changelog_archives.INDEX}
                                       and not re.fullmatch(r"changelog/CHANGELOG-V[0-9]+\.md", path) for path in staged):
            raise Error("Stage only the release ledger and generated changelog files")
    if kind == "maintenance" and staged != set(state["report"]["files"]):
        raise Error("The staged paths differ from the maintenance report")
    if kind == "maintenance":
        entries = index_entries(project, index)
        if any(stage != "0" for _, _, stage in entries.values()):
            raise Error("Resolve the unmerged index before committing maintenance")
        actual = {path: oid for path, (_, oid, _) in entries.items() if path in staged}
        if any(actual.get(path) != oid for path, oid in state["prepared_entries"].items()):
            raise Error("The staged bytes differ from the maintenance plan")
    if message_file:
        from .git_standard import Commit

        proposed = Commit("", (head,) if head else (), "", "", message_file.read_text(encoding="utf-8-sig"))
        declared = technical(proposed)
        if declared != (None if kind == "functional" else kind):
            raise Error("The proposed message does not match the commit session")
        values = trailers(proposed)
        if kind == "changelog" and values[CHANGELOG_FOR.casefold()] != [head]:
            raise Error("The changelog must reference the immediately preceding functional commit")
        if kind == "maintenance" and (values[MAINTENANCE_FOR.casefold()] != [row["commit"] for row in pairs]
                                      or values[SESSION_BASE.casefold()] != [state["base"] or EMPTY]):
            raise Error("The maintenance message must reference all functional commits in the session")
    return {"ok": True, "kind": kind, "staged_files": len(staged)}


def before_push(project, ref=None):
    head = git.revision(project.root, ref or "HEAD")
    with snapshot(project, head) as candidate:
        from .cli import validate

        rules = git.policy(candidate)
        if head == git.revision(project.root, "HEAD", empty=True) and (state := read_session(project)):
            pairs, terminal = collect(candidate, rules, state["base"], head)
            if (not terminal and state.get("completed_head") != head) or (pairs and len(pairs) != state["expected"]):
                return {"ok": False, "status": "session-incomplete", "functional_commits": pairs}
        report = changelog.scan(candidate, rules, at=head)
        if not report["ok"]:
            return {"ok": False, "status": "changelog-incomplete", "issues": report["issues"][:10],
                    "missing": [entry["sha"] for entry in report["missing"][:10]]}
        # Without a remote base, use the same policy window as a full CI check.
        messages = git.validate_items(candidate.root, rules, report["integrated"])
        if not messages["ok"]:
            return messages | {"status": "invalid-commit-messages"}
        if issues := session_issues(candidate, rules, head):
            return {"ok": False, "status": "session-incomplete", "issues": issues}
        result = validate(candidate, installation_project=project)
        if not result["ok"]:
            return {"ok": False, "status": "invalid-project", "issues": result["issues"][:10]}
        names = document_naming.inventory(candidate)
        moves, naming_issues = document_naming.plan(candidate, names)
        _, findings, _, _ = document_links.plan(candidate, [], names, all_files=True, check=True)
        issues = [*naming_issues, *({"code": "invalid-name", "path": move.old} for move in moves),
                  *[item for item in findings if item["code"] != "protected-document"]]
        if issues:
            return {"ok": False, "status": "invalid-documentation", "issues": issues[:10], "unresolved": len(issues)}
    return {"ok": True, "status": "ready-for-review", "head": head}


def session_issues(project, rules, head):
    adoption = rules.data["changelog"].get("session_start_after")
    if adoption is None or head is None:
        return []
    base = adoption
    active = None
    previous = adoption
    for sha in [*commit_range(project, adoption, head), None]:
        item = git.commit(project.root, sha) if sha else None
        kind = technical(item) if item else None
        if kind == "changelog":
            association = trailers(item)[SESSION_BASE.casefold()]
            if len(association) != 1 or changelog_target(project, rules, item) != previous:
                return [{"code": "invalid-session-changelog", "sha": sha}]
            if association[0] == base:
                active = sha
        if active and (not item or kind == "changelog" and association[0] != base):
            functional, _ = collect(project, rules, base, active)
            with snapshot(project, active) as candidate:
                report = prepare(candidate, mode="targeted" if len(functional) == 1 else "global",
                                 shas=commit_range(candidate, base, active), base=base, apply=True)
                if not report["ok"] or dirty_files(candidate):
                    return [{"code": "session-maintenance-missing", "sha": active}]
            base, active = active, None
            if item and association[0] == base:
                active = sha
        if kind == "changelog" and active != sha:
            return [{"code": "invalid-session-base", "sha": sha}]
        if kind == "maintenance":
            if not active or not terminal_valid(project, rules, item):
                return [{"code": "invalid-session-maintenance", "sha": sha}]
            base, active = sha, None
        if kind is None and item and previous != base and previous != active:
            return [{"code": "session-changelog-missing", "sha": previous}]
        if sha is None and previous not in {base, active}:
            return [{"code": "session-changelog-missing", "sha": previous}]
        previous = sha
    return []


def register(group, action):
    before = action(group, "before-commit", "validate the staged commit session operation")
    before.add_argument("--message-file", type=Path)
    push = action(group, "before-push", "validate the committed project intended for publication")
    push.add_argument("--head")
    after = action(group, "after-commit", "prepare one maintenance change set at the end of the session")
    mode = after.add_mutually_exclusive_group()
    mode.add_argument("--commit")
    mode.add_argument("--all", action="store_true")
    mode.add_argument("--list", action="store_true")
    after.add_argument("--dry-run", action="store_true")
    after.add_argument("--verbose", action="store_true")
    sessions = action(group, "session", "manage a worktree-local commit session").add_subparsers(
        dest="session_action", required=True)
    start = action(sessions, "start", "record the base and planned functional commit count")
    start.add_argument("--count", type=int, default=1)
    start.add_argument("--agent-id")
    start.add_argument("--developer-id", action="append", default=[])
    action(sessions, "status", "show the session and commit associations")
    record = action(sessions, "changelog", "record the last functional commit in the existing changelog")
    record.add_argument("--input")
    finish = action(sessions, "finish", "prepare final maintenance once")
    finish.add_argument("--dry-run", action="store_true")
    finish.add_argument("--verbose", action="store_true")
