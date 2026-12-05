import json
import os

import pytest

from devblueprint import changelog, changelog_redirects, git_standard, release_ledger
from devblueprint.core import Error, Project, git
from devblueprint.document_naming import move_file
from test_git_standard import commit


def test_rename_collision_preserves_both_files(tmp_path):
    source = tmp_path / "source.md"
    destination = tmp_path / "existing.md"
    source.write_bytes(b"Source document")
    destination.write_bytes(b"Independent document")
    with pytest.raises(Error, match="Destination already exists"):
        move_file(source, destination)
    assert source.read_bytes() == b"Source document"
    assert destination.read_bytes() == b"Independent document"
    assert not list(tmp_path.glob(".blueprint-rename-*"))


def test_roadmap_names_are_descriptive_and_ids_survive_title_changes(generated, invoke):
    args = ("--project", generated, "roadmap")
    milestone = invoke(*args, "add", "milestone", "--title", "Fondations du projet",
                       "--objective", "Stabiliser", "--criterion", "Valider", "--apply")
    feature = invoke(*args, "add", "feature", "--parent", milestone["id"], "--title", "Réparation des liens",
                     "--short-description", "Un deux trois quatre cinq six sept huit neuf dix onze",
                     "--objective", "Réparer", "--criterion", "Vérifier", "--apply")
    assert milestone["path"] == "docs/roadmap/M001-fondations-du-projet/M001.md"
    assert feature["path"].split("/")[-2:] == ["F001-un-deux-trois-quatre-cinq-six-sept-huit-neuf-dix", "M001-F001.md"]
    path = generated / feature["path"]
    path.write_text(path.read_text(encoding="utf-8").replace("Réparation des liens", "Références fiables"),
                    encoding="utf-8")
    assert invoke(*args, "validate")["ok"]
    assert invoke("--project", generated, "docs", "naming", "check")["operations"] == []


def test_nested_and_case_only_naming_repairs_paths_and_generated_prompt_label(generated, invoke, tmp_path):
    args = ("--project", generated)
    milestone = invoke(*args, "roadmap", "add", "milestone", "--title", "Socle",
                       "--objective", "Stabiliser", "--criterion", "Valider", "--apply")
    feature = invoke(*args, "roadmap", "add", "feature", "--parent", milestone["id"],
                     "--title", "Journal Git", "--objective", "Tracer", "--criterion", "Vérifier", "--apply")
    directory = (generated / feature["path"]).parent
    directory.rename(directory.with_name("F001"))
    directory.parent.rename(directory.parent.with_name("M001"))
    path = generated / "docs/roadmap/M001/F001/M001-F001.md"
    path.write_text(path.read_text(encoding="utf-8").replace(feature["path"], path.relative_to(generated).as_posix()),
                    encoding="utf-8")
    prompt = tmp_path / "request.md"
    prompt.write_bytes(b"Original bytes\r\n")
    original = invoke(*args, "roadmap", "record-prompt", "--input", prompt, "--title", "Change request",
                      "--scope", "M001", "--scope", "M001-F001", "--apply")
    commit(generated, "📝 docs: add roadmap fixtures")
    guide = generated / "docs/guide-011-installation.md"
    guide.write_text("# Installation\n", encoding="utf-8")
    reader = generated / "docs/reader.md"
    reader.write_text("[Manual caption](guide-011-installation.md)\n", encoding="utf-8")
    git(generated, "add", "--", "docs")
    tree = git(generated, "write-tree")
    preview = invoke(*args, "docs", "naming", "repair", "--all", "--dry-run")
    assert preview["directories_renamed"] == 2 and preview["files_renamed"] == 1
    assert path.is_file()
    result = invoke(*args, "docs", "naming", "repair", "--all", "--apply")
    assert result["links_repaired"] >= 2
    assert "GUIDE-011-installation.md" in os.listdir(guide.parent)
    assert reader.read_text(encoding="utf-8") == "[Manual caption](GUIDE-011-installation.md)\n"
    reference = next((generated / feature["path"]).parent.glob("prompts/*-reference.md"))
    original_path = next((generated / milestone["path"]).parent.glob("prompts/*-change-request.md"))
    contents = reference.read_text(encoding="utf-8")
    assert f"[{original_path.stem}](../../prompts/{original_path.name})" in contents
    assert f"[{original['original']['metadata']['id']}" not in contents
    assert original_path.read_bytes().endswith(b"Original bytes\r\n")
    assert git(generated, "write-tree") == tree
    assert invoke(*args, "docs", "naming", "repair", "--all", "--apply")["operations"] == []
    assert invoke(*args, "doc", "sync", "--check")["ok"]


@pytest.mark.parametrize("roadmap_folder", [False, True], ids=["filename", "roadmap-folder"])
def test_changelog_verifies_a_renamed_plain_document_with_repaired_links(generated, invoke, tmp_path, roadmap_folder):
    def run(*args, **kwargs):
        return invoke("--project", generated, *args, **kwargs)

    old_dir = new_dir = "docs"
    if roadmap_folder:
        milestone = run("roadmap", "add", "milestone", "--title", "Socle",
                        "--objective", "Stabiliser", "--criterion", "Valider", "--apply")
        directory = (generated / milestone["path"]).parent
        new_dir = directory.relative_to(generated).as_posix()
        directory.rename(directory.with_name("M001"))
        old_dir = "docs/roadmap/M001"
    source = f"{old_dir}/guide-011-installation.md"
    target = f"{new_dir}/GUIDE-011-installation.md"
    dependency = "guide-012-configuration.md"
    original = b"# Installation\r\n\r\n[Configuration](guide-012-configuration.md?view=full#settings)\r\n"
    (generated / source).write_bytes(original)
    (generated / old_dir / dependency).write_bytes(b"# Settings\n")
    commit(generated, "📝 docs(core): add installation and configuration guides")
    run("changelog", "migrate", "--timeline", "--apply")

    payload = tmp_path / "entry.json"

    def record(description, references):
        payload.write_text(json.dumps({"summary": description, "references": references, "changes": [
            {"type": "docs", "description": description}]}), encoding="utf-8")
        run("changelog", "record", "--input", payload)

    old_href, new_href = f"{source}#installation", f"{target}#installation"
    record("Add user guides.", [old_href])
    project = Project.load(generated)
    rules = git_standard.policy(project)
    before = release_ledger.load(project)

    assert run("docs", "naming", "repair", "--all", "--apply")["ok"]
    relocated = (generated / target).read_bytes()
    assert relocated == original.replace(b"guide-012-configuration.md", b"GUIDE-012-configuration.md")
    after = release_ledger.load(project)
    assert after == before | {"reference_redirects": {old_href: new_href}}
    assert f"<{new_href}>" in (generated / "CHANGELOG.md").read_text(encoding="utf-8")
    assert run("changelog", "validate")["ok"]

    lookalike = f"{new_dir}/GUIDE-099-lookalike.md"
    for tampered in (relocated.replace(b"[Configuration]", b"[Different content]"),
                     relocated.replace(b"GUIDE-012-configuration.md", b"GUIDE-099-lookalike.md")):
        (generated / target).write_bytes(tampered)
        failure = run("changelog", "generate", code=1)
        assert failure["details"]["issues"] == [{"code": "unverified-reference-redirect", "reference": old_href}]
    (generated / target).write_bytes(relocated)

    # The naming command leaves the index alone; record the exact case on Windows too.
    git(generated, "update-index", "--force-remove", "--", source, f"{old_dir}/{dependency}")
    renamed = commit(generated, "📝 docs(core): normalize guide names")
    assert changelog.snapshot_bytes(generated, renamed, source) is None
    assert changelog.snapshot_bytes(generated, renamed, target) is not None
    record("Normalize guide names.", [])
    assert run("changelog", "validate")["ok"]
    assert not run("changelog", "generate")["would_change"]
    recorded = commit(generated, "📝 docs(changelog): record name normalization")
    archived = release_ledger.load(project, at=renamed)
    positions = release_ledger.positions(changelog.history(generated, rules, at=renamed))

    edited = relocated + b"\r\nLater installation instructions.\r\n"
    (generated / target).write_bytes(edited)
    assert not run("changelog", "generate")["would_change"]
    edited_commit = commit(generated, "📝 docs(core): clarify installation instructions")
    record("Clarify installation instructions.", [])
    assert run("changelog", "validate")["ok"]
    edited_positions = release_ledger.positions(changelog.history(generated, rules, at=edited_commit))
    edited_ledger = release_ledger.load(project, at=edited_commit)
    assert f"<{new_href}>" in release_ledger.render_history(
        project, rules, edited_ledger, edited_positions, at=edited_commit)

    (generated / lookalike).write_bytes(edited)
    forged = after | {"reference_redirects": {old_href: f"{lookalike}#installation"}}
    with pytest.raises(Error, match="References no longer match"):
        release_ledger.render_history(project, rules, forged, positions)

    (generated / target).write_bytes(edited.replace(b"# Installation", b"# Setup"))
    failure = run("changelog", "generate", code=1)
    assert failure["details"]["issues"] == [{"code": "unverified-reference-redirect", "reference": old_href}]
    assert f"<{new_href}>" in release_ledger.render_history(project, rules, archived, positions, at=renamed)
    assert changelog.scan(project, rules, at=recorded)["ok"]


@pytest.mark.parametrize("recreated", [False, True], ids=["edited-at-rename", "recreated-target"])
def test_changelog_rejects_later_matching_bytes_without_continuous_rename_proof(generated, recreated):
    source, target = "docs/guide-011-installation.md", "docs/GUIDE-011-installation.md"
    original = b"# Installation\n\n[Configuration](guide-012-configuration.md)\n"
    moved = original.replace(b"guide-012-configuration.md", b"GUIDE-012-configuration.md")
    (generated / source).write_bytes(original)
    commit(generated, "📝 docs(core): add installation guide")
    project = Project.load(generated)
    redirects = {f"{source}#installation": f"{target}#installation"}

    (generated / source).unlink()
    git(generated, "update-index", "--force-remove", "--", source)
    (generated / target).write_bytes(moved if recreated else moved + b"\nUnrelated changes at the rename.\n")
    renamed = commit(generated, "📝 docs(core): rename installation guide")
    if recreated:
        assert changelog_redirects.verified(project, "CHANGELOG.md", "", redirects, at=renamed) == redirects
        (generated / target).unlink()
        commit(generated, "📝 docs(core): remove installation guide")

    (generated / target).write_bytes(moved)
    later = commit(generated, "📝 docs(core): write expected installation guide content")
    with pytest.raises(Error, match="References no longer match"):
        changelog_redirects.verified(project, "CHANGELOG.md", "", redirects, at=later)
