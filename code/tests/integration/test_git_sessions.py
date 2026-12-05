import json

import pytest

from devblueprint.core import git
from devblueprint import external_tools, modules
from test_git_standard import commit, configure, write_log


def stage_commit(project, title, *paths):
    git(project, "-c", "core.ignorecase=false", "add", "-A", "--", *paths)
    git(project, "-c", "user.name=Commit Agent", "-c", "user.email=commit@example.invalid",
        "-c", "commit.gpgsign=false", "commit", "-m", title)
    return git(project, "rev-parse", "HEAD")


@pytest.mark.parametrize("completed", [False, True], ids=["unfinished", "completed"])
def test_legacy_session_is_preserved_when_switching_branches(generated, invoke, tmp_path, completed):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    base = commit(generated, "✨ feat(core): establish the project")
    original = git(generated, "branch", "--show-current")
    state = {"schema_version": 1, "branch": f"refs/heads/{original}", "base": base, "expected": 1}
    if completed:
        state["completed_head"] = base
    else:
        (generated / "notes.txt").write_text("First branch\n", encoding="utf-8")
        functional = stage_commit(generated, "✨ feat(core): add notes", "notes.txt")
    legacy = generated / ".git/blueprint-commit-session.json"
    legacy.write_text(json.dumps(state), encoding="utf-8")

    git(generated, "switch", "-c", "review/new-session")
    git(generated, "config", "user.name", "Commit Agent")
    git(generated, "config", "user.email", "commit@example.invalid")
    message = tmp_path / "message"
    message.write_text("✨ feat(core): work on another branch\n", encoding="utf-8")
    run("git", "validate", "--hook", "--message-file", message)
    assert run("git", "session", "status")["status"] == "no-active-session"
    run("git", "session", "start", "--count", 2)

    git(generated, "switch", original)
    previous = run("git", "session", "status")
    assert previous["status"] == ("complete" if completed else "in-progress")
    assert previous["planned"] == 1
    assert previous["functional_commits"] == ([] if completed else [{"commit": functional}])
    git(generated, "switch", "review/new-session")
    assert run("git", "session", "status")["planned"] == 2


@pytest.mark.parametrize("collision", ["CHANGELOG.md", "changelog/CHANGELOG-V1.md"], ids=["truncated", "untracked"])
def test_session_changelog_preserves_conflicting_empty_file(generated, invoke, tmp_path, collision):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    configure(generated, version={"format": "text", "path": "VERSION"})
    version = generated / "VERSION"
    version.write_text("1.0.0\n", encoding="utf-8")
    commit(generated, "✨ feat(core): establish the project")
    write_log(generated, run("changelog", "scan", code=1))
    run("changelog", "migrate", "--timeline", "--apply")
    # Model a project that stores the changelog with CRLF in Git.
    with (generated / ".gitattributes").open("a", encoding="utf-8") as attributes:
        attributes.write("\nCHANGELOG.md -text\n")
    log = generated / "CHANGELOG.md"
    log.write_bytes(log.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    commit(generated, "📝 docs(changelog): adopt continuous history")
    run("git", "session", "start")
    version.write_text("2.0.0\n", encoding="utf-8")
    stage_commit(generated, "🔖 release(core): declare version 2.0.0", "VERSION")
    payload = tmp_path / "entry.json"
    payload.write_text(json.dumps({"summary": "Declares version 2.0.0.",
                                   "version_summary": ["Declares the new major version."],
                                   "changes": [{"type": "docs", "description": "Explain the new version."}]}),
                       encoding="utf-8")
    path = generated / collision
    clean = path.read_bytes() if path.exists() else None
    if collision == "CHANGELOG.md":
        assert clean and b"\r\n" in clean
    else:
        assert clean is None
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(b"")
    ledger = generated / "config/releases.yml"
    saved_ledger = ledger.read_bytes()

    assert run("git", "session", "changelog", "--input", payload, code=1)["error"] == (
        f"Local changes overlap the changelog: {collision}"
    )
    assert path.read_bytes() == b""
    assert ledger.read_bytes() == saved_ledger
    if clean is None:
        path.unlink()
    else:
        path.write_bytes(clean)
    receipt = run("git", "session", "changelog", "--input", payload)
    assert collision in receipt["files"] and path.read_bytes()


@pytest.mark.parametrize("historical_exception", [False, True], ids=["invalid", "historical-exception"])
def test_before_push_applies_commit_message_policy_to_selected_history(
    generated, invoke, monkeypatch, historical_exception,
):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    original = git(generated, "branch", "--show-current")
    boundary = commit(generated, "Legacy subject outside the policy window")
    git(generated, "switch", "-c", "review/message-policy")
    configure(generated, changelog={"start_after": boundary})
    functional = commit(generated, "🐛 feat(core): add support with the wrong Gitmoji")
    if historical_exception:
        configure(generated, historical_gitmoji_mismatches=[functional])
        commit(generated, "🔧 chore(core): declare the historical policy exception")
    write_log(generated, run("changelog", "scan", code=1))
    log = generated / "CHANGELOG.md"
    log.write_text(log.read_text(encoding="utf-8").replace(
        "#### 🔧 Configuration", "#### Changes\n\n- Update support.\n\n#### Impact\n\nSupport is available.\n\n#### 🔧 Configuration",
    ), encoding="utf-8")
    tip = commit(generated, "📝 docs(changelog): document covered commits")
    assert run("changelog", "scan")["ok"]
    git(generated, "switch", original)
    for module, attribute in ((external_tools, "check_links"), (modules, "lint")):
        monkeypatch.setattr(module, attribute, lambda context: {"ok": True})

    result = run("git", "before-push", "--head", tip, code=0 if historical_exception else 1)
    if historical_exception:
        assert result["head"] == tip
    else:
        assert result["status"] == "invalid-commit-messages"
        assert result["invalid"] == [{"sha": functional, "issues": ["gitmoji-type-mismatch"]}]


@pytest.mark.parametrize(("count", "mode"), [(1, "targeted"), (2, "global")])
def test_session_pairs_then_one_terminal_maintenance(generated, invoke, tmp_path, monkeypatch, count, mode):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    configure(generated, version={"format": "text", "path": "VERSION"})
    (generated / "VERSION").write_text("1.0.0\n", encoding="utf-8")
    commit(generated, "✨ feat(core): establish the project")
    write_log(generated, run("changelog", "scan", code=1))
    run("changelog", "migrate", "--timeline", "--apply")
    base = commit(generated, "📝 docs(changelog): adopt continuous history")
    run("git", "session", "start", "--count", count, "--agent-id", "developer", "--developer-id", "developer", code=1)
    assert run("git", "session", "start", "--count", count)["session_base"] == base
    assert run("git", "after-commit")["status"] == "no-functional-commits"
    payload = tmp_path / "entry.json"
    payload.write_text(json.dumps({"summary": "Introduces a guide.",
                                   "changes": [{"type": "docs", "description": "Explain installation."}]}),
                       encoding="utf-8")
    (generated / "docs/guide-011-installation.md").write_text("# Install\n", encoding="utf-8")
    pairs = []
    for number in range(count):
        paths = ["docs/guide-011-installation.md"] if number == 0 else ["notes.txt"]
        if number:
            (generated / "notes.txt").write_text("Second change\n", encoding="utf-8")
        functional = stage_commit(generated, "📝 docs(core): document installation", *paths)
        assert run("git", "after-commit", code=1)["status"] == "session-incomplete"
        untracked = generated / "independent.txt"
        untracked.write_text("Other agent\n", encoding="utf-8")
        receipt = run("git", "session", "changelog", "--input", payload)
        assert untracked.read_text(encoding="utf-8") == "Other agent\n"
        assert "independent.txt" not in receipt["files"]
        untracked.unlink()
        technical = stage_commit(generated, receipt["suggested_commit_message"], *receipt["files"])
        pairs.append({"commit": functional, "changelog": technical})
        assert run("git", "session", "status")["functional_commits"] == pairs
    assert run("git", "before-push", code=1)["status"] == "session-incomplete"
    preview = run("git", "after-commit", "--dry-run")
    assert preview["maintenance_mode"] == mode and preview["files_renamed"] == 1
    untracked = generated / "independent.txt"
    untracked.write_text("Other agent\n", encoding="utf-8")
    report = run("git", "after-commit")
    assert report["status"] == "maintenance-required"
    assert "independent.txt" not in report["files"]
    assert untracked.read_text(encoding="utf-8") == "Other agent\n"
    assert run("git", "after-commit") == report
    assert report["index_removals"] == ["docs/guide-011-installation.md"]
    git(generated, "update-index", "--force-remove", "--", *report["index_removals"])
    technical = stage_commit(generated, report["suggested_commit_message"],
                             *(path for path in report["files"] if path not in report["index_removals"]))
    assert run("git", "after-commit")["status"] == "already-complete"
    # Keep required module validation offline while exercising the committed tree and Git checks.
    for module, attribute in ((external_tools, "check_links"), (modules, "lint")):
        monkeypatch.setattr(module, attribute, lambda context: {"ok": True})
    assert run("git", "before-push")["head"] == technical
    coverage = run("changelog", "validate")
    assert technical in coverage["exempt"] and all(pair["changelog"] in coverage["exempt"] for pair in pairs)
    if count == 1:
        (generated / "forged.txt").write_text("Unauthorized change\n", encoding="utf-8")
        forged = stage_commit(generated, report["suggested_commit_message"], "forged.txt")
        assert {"code": "invalid-technical-commit", "sha": forged} in run("changelog", "validate", code=1)["issues"]
