"""Exercise an auto-update and a CLI recovery without changing the real checkout."""

import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import pytest

from conftest import commit
from devblueprint.core import TEMPLATE_DIRECTORY, Project, atomic_write, git, json_text, read_yaml
from devblueprint.distribution import files, manifest, owner, read_base
from devblueprint.modules import text_hash


CHECKOUT = Path(__file__).resolve().parents[3]
EXCLUDED = shutil.ignore_patterns("__pycache__")


@pytest.fixture
def self_host():
    # Keep the checkout root short enough for nested roadmap archives on Windows.
    with TemporaryDirectory(prefix="db-copier-") as directory:
        yield make_self_host(Path(directory))


def make_self_host(root):
    for name in (
        ".agents", ".blueprint", ".copier-answers.yml", ".devcontainer", ".dockerignore", ".gitattributes",
        ".github", ".gitignore", ".vscode", "AGENTS.md", "CHANGELOG.md", "README.md", "blueprint.lock.yml",
        "code", "config", "copier.yml", "distribution.yml", "docker", "docs", "project.yml",
        "pyproject.toml",
    ):
        source = CHECKOUT / name
        destination = root / name
        if source.is_dir():
            shutil.copytree(source, destination, ignore=EXCLUDED)
        else:
            shutil.copyfile(source, destination)
    # Model a clean installed release in the disposable checkout. A newer
    # template can change a managed file that was previously patched in the
    # real checkout. Keep shared baselines so their conflicts are exercised.
    project = Project.load(root)
    installed = read_base(project)
    for relative, record in installed["files"].items():
        path = project.path(relative)
        if record["owner"] == "managed" and path.is_file():
            record["sha256"] = text_hash(path.read_bytes())
    atomic_write(root / ".blueprint/base.json", json_text(installed))
    git(root, "init", "--quiet")
    commit(root, "Self-hosted checkout with installed stable blueprint")
    return root


def test_checkout_uses_the_project_contract_and_separate_template(invoke):
    project = Project.load(CHECKOUT, exact=True)
    assert project.data["project"]["id"] == "devblueprint"
    assert project.logical("code") == "code"
    assert project.data["modules"]["markdownlint"]["enabled"]
    assert invoke("--project", CHECKOUT, "validate", "--contracts-only")["ok"]
    assert invoke("--project", CHECKOUT, "lock", "check")["lock"]["blueprint_version"] == project.version()

    template = CHECKOUT / TEMPLATE_DIRECTORY
    assert read_yaml(CHECKOUT / "copier.yml")["_subdirectory"] == TEMPLATE_DIRECTORY
    assert not (template / ".blueprint/VERSION").samefile(CHECKOUT / ".blueprint/VERSION")
    assert not (template / ".blueprint/base.json").exists()
    reference = read_base(project)
    assert all(not name.startswith("code/") for name in reference["files"])
    assert owner("code/template/.blueprint/VERSION", manifest(project), project) == "project"
    assert owner(".blueprint/VERSION", manifest(project), project) == "managed"


def test_self_update_from_own_git_commit_preserves_all_project_code(self_host, tmp_path, invoke):
    version_file = ".blueprint/VERSION"
    installed = (self_host / version_file).read_text(encoding="utf-8").strip()
    candidate = (self_host / TEMPLATE_DIRECTORY / version_file).read_text(encoding="utf-8").strip()
    shared = (".vscode/settings.json", ".vscode/tasks.json", ".agents/README.md",
              ".github/workflows/documentation.yml", "AGENTS.md")
    if candidate == installed:
        major, minor, patch = installed.split(".")
        candidate = f"{major}.{minor}.{int(patch) + 1}"
        for relative in (version_file, ".blueprint/manifest.yml", "blueprint.lock.yml"):
            path = self_host / TEMPLATE_DIRECTORY / relative
            atomic_write(path, path.read_text(encoding="utf-8").replace(installed, candidate, 1))
        for relative in shared:
            path = self_host / TEMPLATE_DIRECTORY / relative
            atomic_write(path, "\n" + path.read_text(encoding="utf-8"))
        commit(self_host, "Temporary next version and shared-file changes")
    revision = git(self_host, "rev-parse", "HEAD")
    flags = ("--template", self_host, "--ref", revision)

    child = tmp_path / "Candidate"
    generated = invoke("init", child, *flags)
    assert generated["revision"] == revision
    assert generated["blueprint_version"] == candidate
    assert set(files(child / "code")) == {".gitkeep"}
    assert not (child / "code/AGENTS.md").exists()
    assert not (child / "code/template").exists()
    assert (child / "AGENTS.md").read_bytes() == (self_host / TEMPLATE_DIRECTORY / "AGENTS.md").read_bytes()
    assert invoke("--project", child, "validate", "--contracts-only")["ok"]

    own_code = self_host / "code/private.txt"
    atomic_write(own_code, "Keep these project bytes.\n")
    update = ("--project", self_host, "update", *flags)
    assert "Commit or stash" in invoke(*update, "--plan", code=1)["error"]
    commit(self_host, "Project-specific code")
    backup = git(self_host, "rev-parse", "HEAD")
    before = {name: file.read_bytes() for name, file in files(self_host / "code").items()}

    # Keep the shared files already customized by the self-hosted checkout.
    result = invoke(*update, "--plan", code=1)
    assert {item["path"] for item in result["conflicts"]} == set(shared)
    update = (*update, *(arg for name in shared for arg in ("--preserve", name)))
    customized = shared
    root_configuration = {name: (self_host / name).read_bytes() if (self_host / name).exists() else None
                          for name in customized}
    plan = invoke(*update, "--plan")
    assert (plan["from_version"], plan["to_version"], plan["git_backup"]) == (installed, candidate, backup)
    assert any(item["path"] == ".blueprint/base.json" for item in plan["actions"])
    record_schema = ".blueprint/schemas/changelog-record.schema.json"
    assert record_schema in plan["preserved"]
    assert all(item["path"] != record_schema for item in plan["actions"])
    assert not any(item["path"].startswith("code/") for item in plan["actions"])
    assert not git(self_host, "status", "--porcelain")
    assert invoke(*update)["actions"] == plan["actions"]
    for name, previous in root_configuration.items():
        path = self_host / name
        assert (path.read_bytes() if path.exists() else None) == previous
    assert (self_host / version_file).read_text(encoding="utf-8").strip() == candidate
    assert record_schema in read_base(Project.load(self_host))["files"]
    release_schema = ".blueprint/schemas/release-ledger.schema.json"
    assert (self_host / release_schema).read_bytes() == (child / release_schema).read_bytes()
    assert {name: file.read_bytes() for name, file in files(self_host / "code").items()} == before
    assert invoke("--project", self_host, "validate", "--contracts-only")["ok"]
    assert git(self_host, "rev-parse", "HEAD") == backup


def test_recursive_template_file_is_rejected(self_host, tmp_path, invoke):
    recursive_source = self_host / TEMPLATE_DIRECTORY / "code/template/recursive.txt"
    atomic_write(recursive_source, "A rendered project must not receive this file.\n")
    commit(self_host, "Invalid recursive template content")
    child = tmp_path / "BadChild"
    failure = invoke("init", child, "--template", self_host, "--ref", "HEAD", code=1)
    assert "forbidden file: code/template/recursive.txt" in failure["error"]
    assert not child.exists()


def test_build_from_source_survives_broken_installed_blueprint(tmp_path):
    source = tmp_path / "recovery-source"
    source.mkdir()
    for name in ("copier.yml", "distribution.yml", "pyproject.toml", "README.md"):
        shutil.copyfile(CHECKOUT / name, source / name)
    for name in ("code/src", TEMPLATE_DIRECTORY):
        shutil.copytree(CHECKOUT / name, source / name, ignore=EXCLUDED)
    atomic_write(source / ".blueprint/VERSION", "broken installation\n")
    assert not (source / ".blueprint/schemas").exists()
    output = tmp_path / "dist"
    subprocess.run(
        [sys.executable, "-m", "build", "--no-isolation", "--outdir", str(output)],
        cwd=source, capture_output=True, check=True, timeout=120,
    )
    wheel, = output.glob("devblueprint-*.whl")
    archive, = output.glob("devblueprint-*.tar.gz")
    assert archive.is_file()
    installed = tmp_path / "recovered-package"
    with ZipFile(wheel) as package:
        names = set(package.namelist())
        assert "devblueprint/_bundle/code/template/.blueprint/VERSION" in names
        assert "devblueprint/_bundle/.blueprint/VERSION" not in names
        assert not any("/code/tests/" in name or "/code/template/code/template/" in name for name in names)
        package.extractall(installed)

    python_paths = [str(installed)]
    if existing := os.environ.get("PYTHONPATH"):
        python_paths.append(existing)
    environment = {**os.environ, "PYTHONPATH": os.pathsep.join(python_paths)}
    command = [sys.executable, "-m", "devblueprint"]
    run = subprocess.run(
        [*command, "--version"], cwd=tmp_path, env=environment, capture_output=True, check=True, timeout=60,
    )
    version = tomllib.loads((source / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
    assert run.stdout.decode("utf-8").strip() == f"blueprint {version}"
    child = tmp_path / "RecoveredChild"
    subprocess.run([*command, "init", str(child)], cwd=tmp_path, env=environment, capture_output=True,
                   check=True, timeout=60)
    assert (child / ".blueprint/VERSION").read_text(encoding="utf-8").strip() == version
    assert (source / ".blueprint/VERSION").read_text(encoding="utf-8") == "broken installation\n"
