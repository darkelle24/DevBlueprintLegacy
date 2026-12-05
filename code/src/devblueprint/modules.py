"""Module discovery, lockfile, configuration layers and built-in operations."""

from __future__ import annotations

import hashlib
import os
import platform
import re
import runpy
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from packaging.specifiers import InvalidSpecifier, SpecifierSet

from . import __version__, versions
from .core import (
    Error, Project, atomic_write, bundled, check, json_text, linked, lock_for,
    portable, read_json, read_yaml, schema_check, scoped, user_config, user_root, yaml_text,
)


ASSETS = ("package.json", "package-lock.json", "install.py", "smoke.md", "docker/Dockerfile", ".dockerignore")
MODULE_BASE = ".blueprint/modules"
APPROVED = {
    "markdownlint": "markdownlint-npm", "lychee": "lychee-release",
    "remote-workspace": "remote-workspace-python",
}
ARCHITECTURES = {"amd64": "x64", "x86_64": "x64", "arm64": "arm64", "aarch64": "arm64"}


def sha(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def text_hash(content: bytes) -> str:
    return sha(content.replace(b"\r\n", b"\n"))


def discover(project: Project, *, retirement_update: bool = False) -> dict[str, dict]:
    catalog = project.path(MODULE_BASE)
    if not catalog.is_dir():
        raise Error("Missing module catalog")
    result = {}
    for folder in sorted(catalog.iterdir()):
        if folder.name.startswith("."):
            continue
        if folder.name.casefold() == "openspec":
            if not linked(folder) and folder.is_dir() and (
                retirement_update or not any(item.is_file() or linked(item) for item in folder.rglob("*"))
            ):
                continue
            raise Error("The retired module is still present; migrate the project before validating")
        if linked(folder) or not folder.is_dir():
            raise Error("Invalid entry in the module catalog")
        module = read_yaml(project.require(f"{MODULE_BASE}/{folder.name}/module.yml"))
        check("module", module)
        versions.require(module["module_version"])
        if "tool_version" in module:
            versions.require(module["tool_version"])
        if module["id"] != folder.name:
            raise Error("Module ID differs from its directory")
        base = f"{MODULE_BASE}/{folder.name}/"
        for path in module.get("configuration", {}).values():
            project.require(base + portable(path))
        if docker := module.get("docker"):
            recipe = project.require(base + portable(docker["recipe"]))
            context = project.path(docker["context"])
            if not context.is_dir() or not recipe.is_relative_to(context) or not context.is_relative_to(folder):
                raise Error(f"Invalid Docker context for {folder.name}")
        result[folder.name] = module
    for module in result.values():
        if any(dep not in result for dep in module["dependencies"]):
            raise Error(f"Unknown dependency of {module['id']}")
        compatibility = module.get("compatibility", {})
        if not compatibility.get("dependencies", {}).keys() <= set(module["dependencies"]):
            raise Error(f"Version constraints require declared dependencies: {module['id']}")
        if not set(compatibility.get("incompatible", [])) <= (result.keys() - {module["id"]}):
            raise Error(f"Incompatible modules must be catalog IDs distinct from {module['id']}")
        if "blueprint" in compatibility:
            versions.matches(project.version(), compatibility["blueprint"])
        for dep, window in compatibility.get("dependencies", {}).items():
            versions.matches(result[dep]["module_version"], window)
    baseline = project.path(".blueprint/base.json")
    reference = read_json(baseline) if baseline.is_file() else {}
    inventory = reference.get("files") if isinstance(reference, dict) else None
    installed_catalog = isinstance(inventory, dict) and ".blueprint/agents/catalog.yml" in inventory
    if (installed_catalog or project.path(".blueprint/agents/catalog.yml").is_file()
            or any("activation" in item for item in result.values())):
        for name in sorted(APPROVED):
            official = read_yaml(bundled(f"{MODULE_BASE}/{name}/module.yml"))
            if official.get("activation", {}).get("policy") != "required":
                continue
            if result.get(name, {}).get("activation", {}).get("policy") != "required":
                raise Error(f"Missing required catalog definition: {name}")
            for key in ("activation", "targets", "platforms", "architectures", "platform_architectures"):
                if result[name].get(key) != official.get(key):
                    raise Error(f"Required module compatibility or activation differs from the catalog: {name}")
    return result


def applicable(project: Project, module: dict) -> bool:
    return any(target["usage"] in module.get("targets", {}).get("usages", ("development", "ci", "production"))
               for target in project.data["targets"])


def installation_mode(project: Project, module: dict) -> str:
    return project.data["modules"].get(module["id"], {}).get(
        "installation", module.get("activation", {}).get("installation", "shared"),
    )


def selected(project: Project, catalog: dict[str, dict]) -> list[str]:
    options = project.data["modules"]
    for module_id, config in options.items():
        if module_id not in catalog:
            raise Error(f"Unknown module: {module_id}")
        if config["installation"] not in catalog[module_id]["installations"]:
            raise Error(f"Unsupported installation mode for {module_id}")
    enabled = set()
    for name, module in catalog.items():
        policy = module.get("activation", {}).get("policy", "optional")
        config = options.get(name, {})
        if not applicable(project, module):
            continue
        if policy == "required" and config.get("enabled") is False:
            raise Error(f"Required module cannot be disabled: {name}")
        if config.get("enabled", policy != "optional"):
            if module.get("planned"):
                raise Error(f"Module is planned and has no installation adapter: {name}")
            for target in project.data["targets"]:
                if target["usage"] not in module.get("targets", {}).get("usages", ()):
                    continue
                platform_name = target["platform"]
                architectures = module.get("platform_architectures", {}).get(platform_name, module["architectures"])
                if not module["platforms"][platform_name] or target.get("architecture", architectures[0]) not in architectures:
                    raise Error(f"{name} is incompatible with the {target['platform']}/{target['usage']} target")
            enabled.add(name)
    for name in sorted(enabled):
        compatibility = catalog[name].get("compatibility", {})
        if "blueprint" in compatibility and not versions.matches(project.version(), compatibility["blueprint"]):
            raise Error(f"{name} is incompatible with the installed DevBlueprint version")
        for dep, window in compatibility.get("dependencies", {}).items():
            if not versions.matches(catalog[dep]["module_version"], window):
                raise Error(f"{name} requires {dep} in SemVer range {window}")
        if incompatibilities := sorted(enabled.intersection(compatibility.get("incompatible", []))):
            raise Error(f"{name} is incompatible with active modules: {', '.join(incompatibilities)}")
    ordered = []
    inspecting = set()

    def visit(module_id):
        if module_id in ordered:
            return
        if module_id in inspecting:
            raise Error(f"Cyclic module dependency: {module_id}")
        if module_id not in enabled:
            raise Error(f"Required module must be enabled: {module_id}")
        inspecting.add(module_id)
        for dependency in catalog[module_id]["dependencies"]:
            visit(dependency)
        inspecting.remove(module_id)
        ordered.append(module_id)

    for module_id in sorted(enabled):
        visit(module_id)
    return ordered


def artifact_hashes(project: Project, module_id: str, module: dict) -> dict:
    names = set(ASSETS if module_id == "markdownlint" else ())

    if module_id == "lychee":
        names.add("releases.yml")
    if module_id == "remote-workspace":
        from .remote_workspace import ASSETS as remote_assets
        names.update(remote_assets)
    names.update(module["configuration"].values())
    if docker := module.get("docker"):
        names.add(docker["recipe"])
    return {
        name: text_hash(project.require(f"{MODULE_BASE}/{module_id}/{name}").read_bytes())
        for name in sorted(names)
    }


def expected_lock(project: Project, catalog: dict, cli_range: str) -> dict:
    result = {
        "schema_version": 1,
        "blueprint_version": project.version(),
        "cli_version_range": cli_range,
        "modules": {},
    }
    for module_id in selected(project, catalog):
        module = catalog[module_id]
        entry = {
            "module_version": module["module_version"],
            "tool_version": module["tool_version"],
            "dependencies": module["dependencies"],
            "platforms": {
                target: module.get("platform_architectures", {}).get(target, module["architectures"])
                for target, enabled in module["platforms"].items() if enabled
            },
            "integrity": artifact_hashes(project, module_id, module),
        }
        if docker := module.get("docker"):
            entry["docker_recipe"] = f"{MODULE_BASE}/{module_id}/{docker['recipe']}"
        result["modules"][module_id] = entry
    check("lockfile", result)
    return result


def read_lock(project: Project, *, updating_to: str | None = None) -> dict:
    lock = read_yaml(project.require("blueprint.lock.yml"))
    check("lockfile", lock)
    try:
        compatible = __version__ in SpecifierSet(lock["cli_version_range"])
    except InvalidSpecifier:
        raise Error("Invalid CLI version range in blueprint.lock.yml") from None
    # Allow migration from the canonical V0.1 lock only during a 1.0.0 update.
    # The rendered target and all ordinary CLI operations use the regular compatibility check.
    if not compatible:
        transition = (updating_to == __version__ == "1.0.0"
                      and project.version() == lock["blueprint_version"] == "0.1.2"
                      and lock["cli_version_range"] == ">=0.1.0,<0.2.0")
        if not transition:
            raise Error("Installed CLI is incompatible with blueprint.lock.yml")
    return lock


def lock_check(project: Project, catalog: dict, *, updating_to: str | None = None) -> dict:
    lock = read_lock(project, updating_to=updating_to)
    expected = expected_lock(project, catalog, lock["cli_version_range"])
    if lock != expected:
        raise Error("Lockfile differs from the active catalog. Review and run blueprint lock refresh.")
    return lock


def trusted(module_id: str, module: dict) -> Path:
    if APPROVED.get(module_id) != module["implementation"]:
        raise Error(f"No trusted implementation is registered for {module_id}")
    base = f"{MODULE_BASE}/{module_id}"
    reference = bundled(f"{base}/module.yml")
    expected = read_yaml(reference)
    if module_id == "markdownlint" and "activation" not in module:
        expected = {key: value for key, value in expected.items() if key not in ("activation", "targets")}
    if expected != module:
        raise Error(f"{module_id}: catalog manifest differs from the installed CLI")
    return reference.parent


def assert_trusted_assets(project: Project, module_id: str, catalog: dict) -> Path:
    module = catalog[module_id]
    source = trusted(module_id, module)
    for name, digest in artifact_hashes(project, module_id, module).items():
        if digest != text_hash(scoped(source, name).read_bytes()):
            raise Error(f"{module_id}: catalog asset differs from the installed CLI: {name}")
    return source


def set_enabled(project: Project, catalog: dict, name: str, enabled: bool, mode: str | None, *, plan: bool) -> dict:
    if name not in catalog:
        raise Error(f"Unknown module: {name}")
    current = lock_check(project, catalog)
    modules = project.data["modules"]
    previous = modules.get(name, {"installation": installation_mode(project, catalog[name])})
    modules[name] = {"enabled": enabled, "installation": mode or previous["installation"]}
    lock = expected_lock(project, catalog, current["cli_version_range"])
    if enabled:
        assert_trusted_assets(project, name, catalog)
    for key in set(current["modules"]) & set(lock["modules"]):
        if current["modules"][key] != lock["modules"][key]:
            raise Error(f"Changing activation would alter the locked version of {key}")
    if not plan:
        before = project.require("project.yml").read_bytes()
        project.save()
        try:
            atomic_write(project.path("blueprint.lock.yml"), yaml_text(lock))
        except OSError:
            atomic_write(project.path("project.yml"), before)
            raise
    return {"module": name, **modules[name], "plan": plan, "files": ["project.yml", "blueprint.lock.yml"]}


def refresh(project: Project, catalog: dict, *, plan: bool) -> dict:
    current = read_lock(project)
    for name in selected(project, catalog):
        assert_trusted_assets(project, name, catalog)
    target = expected_lock(project, catalog, current["cli_version_range"])
    module_ids = current["modules"].keys() | target["modules"].keys()
    changes = sorted(name for name in module_ids if current["modules"].get(name) != target["modules"].get(name))
    if not plan and current != target:
        atomic_write(project.path("blueprint.lock.yml"), yaml_text(target))
    return {"plan": plan, "file": "blueprint.lock.yml", "changed_modules": changes, "lock": target}


def configuration_paths(project: Project, name: str) -> tuple[str, str]:
    return f"{project.logical('configuration')}/modules/{name}.yml", f".local/config/modules/{name}.yml"


def effective(project: Project, catalog: dict, name: str, override: dict | None = None) -> dict:
    module = catalog.get(name)
    if module is None:
        raise Error(f"Unknown module: {name}")
    if module.get("planned"):
        raise Error(f"Module is planned and has no configuration: {name}")
    source = assert_trusted_assets(project, name, catalog)
    project_config, local_config = configuration_paths(project, name)
    layers = (
        ("module_default", scoped(source, module["configuration"]["defaults"])),
        ("user", scoped(user_config(), f"modules/{name}.yml")),
        ("project", project.path(project_config)),
        ("local", project.path(local_config)),
    )
    values, origins = {}, {}

    def merge(target, incoming, origin, prefix=""):
        for key, value in incoming.items():
            if not isinstance(key, str):
                raise Error("Module configuration keys must be strings")
            path = f"{prefix}{key}"
            if isinstance(value, dict):
                if not isinstance(target.get(key), dict):
                    target[key] = {}
                    origins.pop(path, None)
                merge(target[key], value, origin, path + ".")
            else:
                for previous in list(origins):
                    if previous.startswith(path + "."):
                        del origins[previous]
                target[key] = value
                origins[path] = origin

    schema = read_json(scoped(source, module["configuration"]["schema"]))
    partial = dict(schema, required=[])
    if "rules" in schema["properties"]:
        partial["properties"] = {**schema["properties"], "rules": dict(schema["properties"]["rules"], required=[])}
    for origin, file in layers:
        if file.exists():
            layer = read_yaml(file)
            check("configuration", layer, origin)
            schema_check(partial, layer["values"], origin)
            merge(values, layer["values"], origin)
            schema_check(schema, values, origin)
    if override:
        merge(values, override, "cli")
    schema_check(schema, values, f"{name} configuration")
    for glob in values.get("globs", []):
        validate_glob(glob)
    return {"values": values, "origins": origins}


def validate_glob(pattern: str) -> None:
    if not pattern.endswith(".md") or pattern.startswith(("!", "#", "-")):
        raise Error("Markdownlint accepts only relative include globs ending in .md")
    portable(re.sub(r"[*?\[\]]", "x", pattern))


def configure(project: Project, catalog: dict, name: str, override: dict | None, *, plan: bool) -> dict:
    selected_module(project, catalog, name)
    result = effective(project, catalog, name, override)
    target = f".local/generated/{name}.yml"
    output = generated_configuration(catalog[name], result["values"])
    if not plan:
        atomic_write(project.path(target), yaml_text(output))
    return {"module": name, "file": target, "plan": plan, "origins": result["origins"]}


def markdownlint_rules(module: dict, values: dict) -> dict:
    rules = dict(values["rules"])
    if module.get("activation") and rules["default"]:
        # DevBlueprint's document title in the YAML metadata and its H1 serve different purposes.
        rules.setdefault("MD025", {"front_matter_title": ""})
    return rules


def generated_configuration(module: dict, values: dict) -> dict:
    if module["id"] == "markdownlint":
        return {"config": markdownlint_rules(module, values), "globs": values["globs"]}
    return values


def clone_id(project: Project) -> str:
    return sha(os.path.normcase(str(project.root)).encode("utf-8"))


def registry_path() -> Path:
    return scoped(user_root(), "registry.json")


def registry() -> dict:
    path = registry_path()
    state = read_json(path) if path.exists() else {"schema_version": 1, "installations": {}}
    check("registry", state)
    return state


def save_registry(state: dict) -> None:
    check("registry", state)
    atomic_write(registry_path(), json_text(state))


def registry_lock():
    return lock_for(scoped(user_root(), "registry.lock"))


def selected_module(project: Project, catalog: dict, name: str) -> dict:
    if name not in selected(project, catalog):
        raise Error(f"Module is not enabled: {name}")
    module = catalog[name]
    lock_check(project, catalog)
    assert_trusted_assets(project, name, catalog)
    return module


@lru_cache
def adapter() -> dict:
    return runpy.run_path(str(bundled(f"{MODULE_BASE}/markdownlint/install.py")))


@dataclass(frozen=True)
class ModuleContext:
    project: Project
    manifest: dict
    lock: dict
    source: Path
    mode: str
    system: str
    architecture: str
    configuration: dict
    installation_project: Project | None = None

    @property
    def name(self) -> str:
        return self.manifest["id"]

    @property
    def permissions(self) -> tuple[str, ...]:
        return tuple(self.manifest["permissions"])


def context(project: Project, catalog: dict, name: str, override: dict | None = None, *,
            installation_project: Project | None = None) -> ModuleContext:
    manifest = selected_module(project, catalog, name)
    lock = read_lock(project)["modules"][name]
    mode = installation_mode(project, manifest)
    system = "docker" if mode == "docker" else platform.system().lower()
    architecture = ARCHITECTURES.get(platform.machine().lower(), "unsupported")
    if system != "docker" and architecture not in lock["platforms"].get(system, []):
        raise Error(f"{name} does not support {system}/{architecture}")
    return ModuleContext(project, manifest, lock, trusted(name, manifest), mode, system,
                         architecture, effective(project, catalog, name, override)["values"], installation_project)


def installation(context: ModuleContext, runtime: tuple) -> tuple[str, Path | str]:
    project = context.installation_project or context.project
    identity = {
        "platform": context.system, "architecture": runtime[2] if context.mode == "docker" else context.architecture,
        "mode": context.mode,
        "lock": context.lock, "runtime": runtime[2:],
    }
    if context.mode == "project":
        identity["clone"] = clone_id(project)
    key = sha(json_text(identity).encode("utf-8"))
    if context.mode == "docker":
        return key, f"devblueprint/{context.name}:{context.lock['tool_version']}-{key[:12]}"
    root = project.path(".local") if context.mode == "project" else user_root()
    return key, scoped(root, installation_directory(context.name, key))


def installation_directory(name: str, key: str) -> str:
    # Keep room for paths inside a clone on Windows. The registry keeps the full digest.
    directory = key[:24] if name == "remote-workspace" else key
    return f"tools/{name}/{directory}"


def same_installation_path(recorded: str, target: Path | str) -> bool:
    if recorded == str(target):
        return True
    if isinstance(target, Path):
        try:
            # Windows can canonicalize a newly created user-data directory through a filesystem alias.
            return target.samefile(recorded)
        except OSError:
            return False
    return False


def docker_process(*args: str) -> subprocess.CompletedProcess:
    executable = shutil.which("docker")
    if not executable:
        raise Error("Docker CLI is unavailable")
    try:
        result = subprocess.run(
            [executable, *args], capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=900, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        raise Error(f"Docker {args[0]} could not complete") from None
    if result.returncode:
        raise Error(f"Docker {args[0]} failed (exit {result.returncode}). Check the Docker daemon and selected context.")
    return result


def runtime_for(context: ModuleContext) -> tuple:
    if context.name == "remote-workspace":
        return ("", "", "bundled", None)
    if context.name == "lychee":
        from .external_tools import release_asset
        asset = release_asset(context)
        return ("", "", asset["sha256"], None)
    if context.mode == "docker":
        result = docker_process("info", "--format", "{{.OSType}} {{.Architecture}} {{.ID}}")
        server = result.stdout.split()
        architecture = ARCHITECTURES.get(server[1]) if len(server) == 3 else None
        if architecture not in context.lock["platforms"].get("docker", []) or server[0] != "linux":
            raise Error("The Docker target requires a compatible Linux daemon")
        return ("docker", "", architecture, server[2])
    implementation = adapter()
    try:
        runtime = implementation["prerequisites"]()

        return runtime
    except implementation["InstallError"] as error:
        raise Error(str(error)) from None


def installed(context: ModuleContext, target: Path | str, runtime: tuple) -> bool:
    if context.name == "remote-workspace":
        try:
            return all(text_hash(scoped(target, name).read_bytes()) == digest
                       for name, digest in context.lock["integrity"].items())
        except (OSError, Error):
            return False
    implementation = adapter()
    try:
        if context.mode == "docker":
            docker_process("image", "inspect", str(target))
            result = docker_process(
                "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
                "--security-opt", "no-new-privileges", str(target), "/opt/markdownlint/smoke.md",
            )
            return f"markdownlint-cli2 v{context.lock['tool_version']}" in result.stdout
        if context.name == "markdownlint":
            implementation["verify_install"](target, context.lock["tool_version"], runtime[0])
        else:
            from .external_tools import verify_install
            verify_install(context, target, runtime)
    except (implementation["InstallError"], Error):
        return False
    return True


def install(context: ModuleContext, *, plan: bool = False) -> dict:
    try:
        runtime = runtime_for(context)
    except Error as error:
        if not plan:
            raise
        return {"module": context.name, "mode": context.mode, "plan": True, "ready": False,
                "prerequisite": str(error)}
    key, target = installation(context, runtime)
    result = {"module": context.name, "mode": context.mode, "target": str(target), "plan": plan}
    if plan:
        return result
    implementation = adapter()
    with registry_lock():
        state = registry()
        entries = state["installations"]
        entry = entries.get(key)
        if entry and not same_installation_path(entry["path"], target):
            raise Error("Registry installation path differs from the computed path")
        users = dict(entry["projects"]) if entry else {}
        healthy = bool(entry and entry["state"] == "installed" and installed(context, target, runtime))
        if not healthy and isinstance(target, Path) and target.exists() and not entry:
            raise Error("Installation directory exists outside the registry")
        users[clone_id(context.project)] = {
            "id": context.project.data["project"]["id"], "root": str(context.project.root),
        }
        entries[key] = {
            "module": context.name, "module_version": context.lock["module_version"],
            "tool_version": context.lock["tool_version"], "platform": context.system,
            "architecture": runtime[2] if context.mode == "docker" else context.architecture,
            "mode": context.mode, "path": str(target),
            "state": "installed" if healthy else "incomplete", "projects": users,
        }
        save_registry(state)
        if not healthy:
            try:
                if context.mode == "docker":
                    docker_process(
                        "build", "--platform", f"linux/{'amd64' if runtime[2] == 'x64' else 'arm64'}",
                        "-t", str(target), "-f", str(context.source / context.manifest["docker"]["recipe"]),
                        str(context.source),
                    )
                    if not installed(context, target, runtime):
                        raise Error("Built image failed the Markdownlint diagnostic")
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with tempfile.TemporaryDirectory(dir=target.parent) as staging:
                        stage = Path(staging) / "install"
                        if context.name == "remote-workspace":
                            install_assets = runpy.run_path(str(context.source / "install.py"))["install"]
                            install_assets(context.source, stage, context.lock["integrity"])
                        elif context.name == "markdownlint":
                            implementation["install"](context.source, stage, context.lock["tool_version"], runtime)
                        else:
                            from .external_tools import install_tool
                            install_tool(context, stage, runtime)
                        # Work under the registry lock and only replace a registered application directory.
                        if target.exists():
                            saved = Path(staging) / "previous"
                            target.rename(saved)
                            try:
                                stage.rename(target)
                            except OSError:
                                saved.rename(target)
                                raise
                        else:
                            stage.rename(target)
            except implementation["InstallError"] as error:
                raise Error(str(error)) from None
            entries[key]["state"] = "installed"
            save_registry(state)
        return {**result, "reused": healthy, "references": len(users)}


def uninstall(project: Project, catalog: dict, name: str, *, plan: bool = False) -> dict:
    if name not in catalog:
        raise Error(f"Unknown module: {name}")
    if plan or not registry_path().exists():
        return detach_installations(project, name, plan=True) | {"plan": plan}
    with registry_lock():
        return detach_installations(project, name, plan=False)


def detach_installations(project: Project, name: str, *, plan: bool) -> dict:
    state = registry()
    clone = clone_id(project)
    matches = [
        (key, entry) for key, entry in state["installations"].items()
        if entry["module"] == name and clone in entry["projects"]
    ]
    actions = []
    for key, entry in matches:
        remaining = len(entry["projects"]) - 1
        if not remaining and entry["mode"] == "project":
            target = project.path(".local/" + installation_directory(name, key))
            if entry["path"] != str(target):
                raise Error("Registry installation path differs from the computed private path")
            if not plan:
                if target.exists():
                    shutil.rmtree(target)
                del state["installations"][key]
                save_registry(state)
        elif not plan:
            del entry["projects"][clone]
            save_registry(state)
        actions.append({"target": entry["path"], "remaining_references": remaining})
    return {"module": name, "plan": plan, "detached": bool(actions) and not plan,
            "installations": actions}


def diagnostics(context: ModuleContext) -> dict:
    runtime = runtime_for(context)
    key, target = installation(context, runtime)
    entry = registry()["installations"].get(key)
    healthy = bool(entry and entry["state"] == "installed"
                   and same_installation_path(entry["path"], target) and installed(context, target, runtime))
    result = {
        "module": context.name, "ok": healthy, "mode": context.mode,
        "locked_version": context.lock["tool_version"],
        "registered": bool(entry and clone_id(context.project) in entry["projects"]),
        "installed": healthy,
    }
    if context.mode == "docker":
        result.update(docker_platform=f"linux/{runtime[2]}")
    elif context.name not in ("lychee", "remote-workspace"):
        result.update(node=runtime[2], npm=runtime[3])
    return result


def module_status(project: Project, catalog: dict, name: str | None = None) -> list[dict]:
    enabled = set(selected(project, catalog))
    if name is not None and name not in catalog:
        raise Error(f"Unknown module: {name}")
    installations = registry()["installations"].values()
    result = []
    for key, manifest in catalog.items():
        if name and key != name:
            continue
        mode = installation_mode(project, manifest)
        records = [
            item for item in installations
            if item["module"] == key and item["mode"] == mode
            and item["module_version"] == manifest["module_version"]
            and item["tool_version"] == manifest.get("tool_version")
            and clone_id(project) in item["projects"]
        ]
        installed_here = any(item["state"] == "installed" for item in records)
        configured = False
        if key in enabled:
            generated = project.path(f".local/generated/{key}.yml")
            if generated.is_file():
                values = effective(project, catalog, key)["values"]
                configured = read_yaml(generated) == generated_configuration(manifest, values)

        result.append({
            "module": key, "available": True, "enabled": key in enabled, "mode": mode,
            "installed": installed_here, "configured": configured,
            "incomplete": any(item["state"] == "incomplete" for item in records),
            "tool_version": manifest.get("tool_version"), "module_version": manifest["module_version"],
            "policy": manifest.get("activation", {}).get("policy", "optional"),
            "required": manifest.get("activation", {}).get("policy") == "required" and applicable(project, manifest),
            "applicable": applicable(project, manifest), "planned": manifest.get("planned", False),
        })
    return result


def lint(context: ModuleContext, *, paths=None, format_files=False) -> dict:
    from . import doc_sections, document_links
    from .documentation import has_verbatim_payload

    runtime = runtime_for(context)
    key, target = installation(context, runtime)
    entry = registry()["installations"].get(key)
    if (not entry or entry["state"] != "installed" or not same_installation_path(entry["path"], target)
            or not installed(context, target, runtime)):
        raise Error("Markdownlint is unavailable. Run blueprint setup.")
    files = set()
    verbatim = set()
    for pattern in context.configuration["globs"]:
        for file in context.project.root.glob(pattern):
            relative = file.relative_to(context.project.root).as_posix()
            if (paths is not None and relative not in paths
                    or any(part.startswith(".") or part == "node_modules" for part in relative.split("/"))):
                continue
            if context.project.path(relative).is_file():
                if format_files:
                    text = document_links.load_text(file.read_bytes())
                    if text is None or document_links.protected(relative, text, ()) or doc_sections.MARKER.search(text):
                        continue
                (verbatim if has_verbatim_payload(file, relative) else files).add(relative)
    if not files:
        if verbatim or paths is not None or format_files:
            return {"module": context.name, "ok": True, "files": 0, "exit_code": 0, "findings": []}
        raise Error("No Markdown files matched the effective configuration")
    with tempfile.TemporaryDirectory() as temporary:
        scope = Path(temporary)
        if context.mode == "docker":
            scope = scope / "workspace"
        for name in sorted(files):
            atomic_write(scoped(scope, name), context.project.require(name).read_bytes())
        atomic_write(scope / ".markdownlint-cli2.yaml", yaml_text({
            "config": markdownlint_rules(context.manifest, context.configuration),
            "globs": [":" + name for name in sorted(files)],
        }))
        if context.mode == "docker":
            if "," in str(scope):
                raise Error("Docker Markdownlint requires a temporary path without a comma")
            if os.name == "posix":
                # The image user must read the mount. Its parent stays private on the host.
                scope.chmod(0o755)
                for path in scope.rglob("*"):
                    path.chmod(0o755 if path.is_dir() else 0o644)
            mount = f"type=bind,src={scope},dst=/workspace" + ("" if format_files else ",readonly")
            args = ["docker", "run", "--rm", "--network", "none", "--read-only", "--mount", mount, str(target), "--config",
                    ".markdownlint-cli2.yaml"]
        else:
            args = [runtime[0], str(adapter()["executable"](target)), "--config", ".markdownlint-cli2.yaml"]
        if format_files:
            args.append("--fix")
        result = subprocess.run(args, cwd=scope, capture_output=True, text=True, encoding="utf-8",
                                errors="replace", check=False, timeout=240)
        if format_files and result.returncode == 0:
            from .distribution import apply_changes

            pending = {}
            for name in sorted(files):
                before = context.project.require(name).read_bytes()
                after = (scope / name).read_bytes()
                if before != after:
                    pending[name] = before, after
            apply_changes(context.project, pending)
    # markdownlint output can include excerpts of project content. Keep only locations/rule identifiers.
    findings = []
    for line in (result.stdout + "\n" + result.stderr).splitlines():
        if match := re.match(r"(.+?\.md:\d+(?::\d+)?)\s+(?:error\s+)?(MD\d{3})\b", line):
            findings.append({"location": match[1], "rule": match[2]})
    return {"module": context.name, "ok": result.returncode == 0, "files": len(files),
            "exit_code": result.returncode, "findings": findings}


def maintenance(project, mode, *, paths=None, apply=False, installation_project=None):
    """Run declared operations through the same trusted module adapters."""
    catalog = discover(project)
    tasks = [(name, step) for name in selected(project, catalog) for step in catalog[name].get("maintenance", ())
             if mode in step["modes"]]
    results = []
    for name, step in sorted(tasks, key=lambda task: task[1]["action"]):
        action = step["action"]
        row = {"module": name, "action": action, "required": step.get("required", True)}
        if apply:
            try:
                configured = context(project, catalog, name, installation_project=installation_project)
                if name == "markdownlint":
                    outcome = lint(configured, paths=paths, format_files=action == "format")
                elif name == "lychee" and action == "validate":
                    from .external_tools import check_links

                    outcome = check_links(configured)
                elif action == "validate":
                    outcome = diagnostics(configured)
                else:
                    raise Error("This module has no formatting adapter")
                row["ok"] = outcome["ok"]
                if not outcome["ok"]:
                    row["issues"] = outcome.get("findings", [])[:10]
            except (Error, OSError, subprocess.TimeoutExpired) as exc:
                row.update(ok=False, message=str(exc) if isinstance(exc, Error) else "Module execution failed")
        results.append(row)
    return results
