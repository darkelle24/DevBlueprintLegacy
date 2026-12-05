"""Reference maintenance using the real Git index and worktree."""

from test_git_standard import commit

from devblueprint.core import git


def test_changed_repairs_unstaged_move_without_staging(generated, invoke):
    docs = generated / "docs"
    (docs / "old.md").write_bytes(b"# Old\r\n\r\n[FAQ](faq.md)\r\n")
    (docs / "faq.md").write_bytes(b"# FAQ\r\n")
    source = generated / "reader.md"
    source.write_bytes(b"[Read](docs/old.md?mode=1#old)\r\n\r\n`[Example](docs/old.md)`\r\n")
    commit(generated, "📝 docs: add linked guides")
    target = docs / "new" / "guide.md"
    target.parent.mkdir()
    (docs / "old.md").rename(target)
    before = git(generated, "write-tree")

    args = ("--project", generated, "docs", "links", "repair", "--changed")
    preview = invoke(*args, "--dry-run")
    assert preview["links_planned"] == 2
    assert b"docs/old.md?mode" in source.read_bytes()
    result = invoke(*args, "--apply")
    assert result["links_repaired"] == 2
    assert source.read_bytes() == b"[Read](docs/new/guide.md?mode=1#old)\r\n\r\n`[Example](docs/old.md)`\r\n"
    assert target.read_bytes() == b"# Old\r\n\r\n[FAQ](../faq.md)\r\n"
    assert git(generated, "write-tree") == before
    assert invoke(*args, "--apply")["links_repaired"] == 0


def test_commit_old_tag_follows_later_rename_without_touching_index(generated, invoke):
    docs = generated / "docs"
    (docs / "first.md").write_text("# Guide\n", encoding="utf-8")
    source = generated / "reader.md"
    source.write_text("[Read](docs/first.md#guide)\n", encoding="utf-8")
    commit(generated, "📝 docs: add guide")
    (docs / "first.md").rename(docs / "second.md")
    commit(generated, "📝 docs: rename guide")
    git(generated, "tag", "guide-move")
    (docs / "second.md").rename(docs / "current.md")
    commit(generated, "📝 docs: rename guide again")
    git(generated, "add", "reader.md")
    before = git(generated, "write-tree")
    head = git(generated, "rev-parse", "HEAD")

    args = ("--project", generated, "docs", "links", "repair", "--commit", "guide-move", "--apply")
    assert invoke(*args)["links_repaired"] == 1
    assert source.read_text(encoding="utf-8") == "[Read](docs/current.md#guide)\n"
    assert git(generated, "write-tree") == before
    assert git(generated, "rev-parse", "HEAD") == head
    assert invoke(*args)["links_repaired"] == 0


def test_changed_repairs_heading_rename_without_removing_fragment(generated, invoke):
    guide = generated / "docs" / "guide.md"
    guide.write_text("# Guide\n\n## Installation\n\nRun the installer.\n", encoding="utf-8")
    reader = generated / "reader.md"
    reader.write_text("[Read](docs/guide.md?mode=1#installation)\n", encoding="utf-8")
    commit(generated, "📝 docs: add guide with anchors")
    guide.write_text(guide.read_text(encoding="utf-8").replace("Installation", "Setup"), encoding="utf-8")
    result = invoke("--project", generated, "docs", "links", "repair", "--changed", "--apply")
    assert result["links_repaired"] == 1
    assert reader.read_text(encoding="utf-8") == "[Read](docs/guide.md?mode=1#setup)\n"


def test_standalone_maintenance_follows_the_selected_older_commit(generated, invoke):
    docs = generated / "docs"
    (docs / "old.md").write_text("# Guide\n", encoding="utf-8")
    reader = generated / "reader.md"
    reader.write_text("[Read](docs/old.md#guide)\n", encoding="utf-8")
    commit(generated, "📝 docs: add guide")
    (docs / "old.md").rename(docs / "middle.md")
    selected = commit(generated, "📝 docs: move guide")
    (docs / "middle.md").rename(docs / "current.md")
    head = commit(generated, "📝 docs: move guide again")
    args = ("--project", generated, "git", "after-commit", "--commit", selected)
    assert invoke(*args, "--dry-run")["links_planned"] == 1
    assert invoke(*args)["links_repaired"] == 1
    assert reader.read_text(encoding="utf-8") == "[Read](docs/current.md#guide)\n"
    assert git(generated, "rev-parse", "HEAD") == head


def test_staged_check_does_not_accept_untracked_destination(generated, invoke):
    reader = generated / "reader.md"
    reader.write_text("[Read](docs/local-guide.md)\n", encoding="utf-8")
    (generated / "docs" / "local-guide.md").write_text("# Guide\n", encoding="utf-8")
    git(generated, "add", "reader.md")
    args = ("--project", generated, "docs", "links", "check", "--changed")
    assert invoke(*args)["unresolved"] == 0
    result = invoke(*args, "--staged", code=1)
    assert result["unresolved"] == 1
    assert result["issues"][0]["source"] == "reader.md"


def test_all_follows_historical_renames_and_preserves_a_deleted_document(generated, invoke):
    docs = generated / "docs"
    (docs / "original.md").write_text("# Guide\n", encoding="utf-8")
    (docs / "retired.md").write_text("# Obsolete\n", encoding="utf-8")
    reader = generated / "reader.md"
    reader.write_text("[Read](docs/original.md#guide)\n\n[Old](docs/retired.md#obsolete)\n", encoding="utf-8")
    git(generated, "config", "remote.origin.url", "https://github.com/example/project.git")
    commit(generated, "📝 docs: add historical guides")
    (docs / "original.md").rename(docs / "middle.md")
    last = commit(generated, "📝 docs: move guide")
    (docs / "middle.md").rename(docs / "current.md")
    (docs / "retired.md").unlink()
    commit(generated, "📝 docs: move guide and retire old guide")

    result = invoke("--project", generated, "docs", "links", "repair", "--all", "--apply")
    assert result["links_repaired"] >= 2
    assert reader.read_text(encoding="utf-8") == (
        "[Read](docs/current.md#guide)\n\n"
        f"[Old](https://github.com/example/project/blob/{last}/docs/retired.md#obsolete)\n"
    )


def test_explicit_move_rewrites_only_recognized_path_fields_and_wikilinks(generated, invoke):
    (generated / "docs" / "new.md").write_text("# Guide\n", encoding="utf-8")
    manifest = generated / "paths.yml"
    manifest.write_text('path: "docs/old.md" # keep\ncomment: "docs/old.md"\n', encoding="utf-8")
    reader = generated / "reader.md"
    reader.write_text("![[docs/old.md|Guide]]\n\n`[[docs/old.md]]`\n", encoding="utf-8")
    result = invoke("--project", generated, "docs", "links", "repair", "--move", "docs/old.md", "docs/new.md", "--apply")
    assert result["links_repaired"] == 2
    assert manifest.read_text(encoding="utf-8") == 'path: "docs/new.md" # keep\ncomment: "docs/old.md"\n'
    assert reader.read_text(encoding="utf-8") == "![[docs/new.md|Guide]]\n\n`[[docs/old.md]]`\n"


def test_old_commit_does_not_redirect_to_reused_destination(generated, invoke):
    docs = generated / "docs"
    (docs / "old.md").write_text("# Guide\n\nFirst document.\n", encoding="utf-8")
    reader = generated / "reader.md"
    reader.write_text("[Read](docs/old.md#guide)\n", encoding="utf-8")
    commit(generated, "📝 docs: add guide")
    target = docs / "new.md"
    (docs / "old.md").rename(target)
    moved = commit(generated, "📝 docs: move guide")
    target.write_text("# Guide\n\nUnrelated document.\n", encoding="utf-8")
    commit(generated, "📝 docs: reuse the same filename")
    result = invoke("--project", generated, "docs", "links", "repair", "--commit", moved[:12], "--apply", code=1)
    assert result["issues"][0]["code"] == "destination-unverified"
    assert reader.read_text(encoding="utf-8") == "[Read](docs/old.md#guide)\n"
