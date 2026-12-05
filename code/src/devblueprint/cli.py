"""Command-line entry points for DevBlueprint V0.1."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from contextlib import nullcontext
from pathlib import Path

from filelock import Timeout

from . import (
    __version__, agent_catalog, changelog, distribution, doc_network, document_links, document_naming, documentation, environment, external_tools,
    git_cli, git_standard, modules, release_ledger, release_manager, remote_workspace, roadmap, vscode_git,
)
from .core import Error, Project, check, emit_report, json_text, parse_yaml


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="blueprint", description="Versioned foundations for autonomous repositories")
    root.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    root.add_argument("--project", type=Path, help="path to the project directory")
    root.add_argument("--json", action="store_true", help="emit JSON (also accepted after subcommands)")
    commands = root.add_subparsers(dest="command", required=True)

    def action(group, name, description, *, plan=False):
        sub = group.add_parser(name, help=description)
        if plan:
            sub.add_argument("--plan", "--dry-run", action="store_true", help="show changes without applying them")
        return sub

    def source(sub):
        sub.add_argument("--template", type=Path, help="approved local template repository")
        sub.add_argument("--ref", help="Git revision in the local template repository")

    def bounded(low, high):
        def parse(value):
            try:
                result = int(value)
                if low <= result <= high:
                    return result
            except ValueError:
                pass
            raise argparse.ArgumentTypeError(f"expected an integer between {low} and {high}")
        return parse

    def selection(sub, *, depth=None):
        sub.add_argument("--limit", type=bounded(1, 500), default=10)
        sub.add_argument("--include-archived", action="store_true")
        if depth is not None:
            sub.add_argument("--depth", type=bounded(0, 20), default=depth)
            sub.add_argument("--direction", choices=("outgoing", "incoming", "both"), default="both")
            sub.add_argument("--relation", choices=doc_network.RELATION_LABELS, action="append")

    def sync_options(sub):
        modes = sub.add_mutually_exclusive_group()
        modes.add_argument("--check", action="store_true", help="fail on drift without writing files")
        modes.add_argument("--plan", "--dry-run", action="store_true", help="plan writes without applying them")
        sub.add_argument("--changed", action="store_true", help="synchronize changes and their dependencies")
        sub.add_argument("--details", action="store_true", help="show the paths of all planned or applied writes")

    init = action(commands, "init", "generate an autonomous project with Copier", plan=True)
    init.add_argument("destination", type=Path)
    init.add_argument("--name")
    init.add_argument("--id")
    init.add_argument("--description", default="")
    init.add_argument("--type", choices=("application", "library", "game", "service", "other"), default="other")
    init.add_argument("--language", action="append", default=[])
    init.add_argument("--setup", action="store_true", help="install the locked tools after creating the project")
    source(init)
    action(commands, "status", "show blueprint, modules and publication state")
    action(commands, "setup", "install and configure active locked modules", plan=True)
    action(commands, "doctor", "diagnose project and active tools")
    validate = action(commands, "validate", "validate the project without modifying its files")
    validate.add_argument(
        "--contracts-only", action="store_true", help="validate project contracts without running external tools",
    )
    validate.add_argument("--changelog-ref", help="validate the changelog committed at a Git ref (CI)")
    update = action(commands, "update", "plan or apply a reviewed Copier template update", plan=True)
    source(update)
    update.add_argument("--preserve", action="append", default=[], metavar="SHARED_PATH",
                        help="resolve a shared-file conflict by keeping the committed project content")

    remote = action(commands, "remote", "manage a Docker workspace for local agents")
    remote_actions = remote.add_subparsers(dest="operation", required=True)
    remote_init = action(remote_actions, "init", "enable and configure the workspace", plan=True)
    remote_init.add_argument("--mode", choices=("local", "docker-local", "docker-remote"))
    remote_init.add_argument("--base-image", help="approved Debian/Python base image pinned by digest")
    remote_init.add_argument("--cpu", type=float)
    remote_init.add_argument("--memory-mb", type=bounded(128, 262144))
    remote_init.add_argument("--host")
    remote_init.add_argument("--port", type=bounded(1, 65535))
    remote_init.add_argument("--user")
    remote_init.add_argument("--identity-file")
    remote_init.add_argument("--known-hosts-file")
    remote_init.add_argument("--agent", dest="agents", choices=("codex", "hermes"), action="append")
    for operation in ("generate", "update"):
        generate = action(remote_actions, operation, "write a reviewed Compose deployment", plan=True)
        generate.add_argument("--wheel", type=Path, help="portable wheel of the installed DevBlueprint version")
    for operation in ("connect", "disconnect"):
        connect = action(remote_actions, operation, "manage the client connection", plan=True)
        connect.add_argument("--agent", choices=("codex", "hermes"))
        connect.add_argument("--config-file", type=Path, help="explicit absolute client configuration path")
    for operation in ("test", "doctor"):
        test = action(remote_actions, operation, "check the transport and MCP workspace")
        test.add_argument("--timeout", type=bounded(2, 120), default=30)
    seed = action(remote_actions, "seed", "import a Git bundle into a new local Docker volume")
    seed.add_argument("--bundle", type=Path, required=True)
    seed.add_argument("--branch", required=True)
    action(remote_actions, "status", "show the selected mode and generation state")

    group = action(commands, "module", "manage catalog modules").add_subparsers(dest="operation", required=True)
    action(group, "list", "list the complete available catalog")
    action(group, "versions", "show independent module, tool and locked versions")
    action(group, "compatibility", "validate active module compatibility and the lockfile")
    action(group, "status", "show available, active, installed and configured states").add_argument("name", nargs="?")

    for operation in ("enable", "disable", "install", "configure", "uninstall", "update", "doctor", "config", "run"):
        sub = action(group, operation, f"{operation} a module", plan=operation in (
            "enable", "disable", "install", "configure", "uninstall", "update",
        ))
        sub.add_argument("name")
        if operation == "enable":
            sub.add_argument("--mode", choices=("shared", "project", "docker"))
        if operation in ("configure", "config", "run"):
            sub.add_argument("--set", action="append", default=[], metavar="KEY=VALUE",
                             help="override a setting such as rules.MD013=true for this invocation")

    group = action(commands, "lock", "inspect and regenerate the portable lockfile").add_subparsers(
        dest="operation", required=True,
    )
    action(group, "check", "check the lock without writing files")
    action(group, "refresh", "regenerate exact lock entries from the approved active catalog", plan=True)

    group = action(commands, "docker", "plan, build, or test a Docker target").add_subparsers(
        dest="operation", required=True,
    )
    for operation in ("plan", "prompt", "build", "test"):
        sub = action(group, operation, f"{operation} a Docker target", plan=operation in ("build", "test"))
        sub.add_argument("--target", choices=environment.DOCKER_TARGETS, default="development")
        if operation == "prompt":
            sub.add_argument("--agent", choices=("codex", "hermes"))

    group = action(commands, "doc", "create, navigate and synchronize Markdown documents").add_subparsers(
        dest="operation", required=True,
    )
    new = action(group, "new", "create a document from a standard template", plan=True)
    new.add_argument("type", choices=documentation.TYPES)
    new.add_argument("title")
    new.add_argument("--summary", required=True)
    action(group, "validate", "validate the documentation network without writing files")
    for name, description in (
        ("find", "locate a document by ID"),
        ("show", "show the full document"),
        ("relations", "show incoming and outgoing relations"),
        ("backlinks", "show incoming relations"),
    ):
        sub = action(group, name, description)
        sub.add_argument("id")
        if name in ("relations", "backlinks"):
            sub.add_argument("--limit", type=bounded(1, 500), default=10)
    action(group, "index", "generate the JSON index and report").add_argument("--check", action="store_true")
    for name in ("sync", "sync-links"):
        sync_options(action(group, name, "synchronize tags, Markdown links and JSON views"))
    graph = action(group, "graph", "explore incoming and outgoing relations")
    graph.add_argument("id")
    selection(graph, depth=2)
    context = action(group, "context", "select a bounded context using document metadata")
    seed = context.add_mutually_exclusive_group(required=True)
    seed.add_argument("id", nargs="?")
    seed.add_argument("--tag")
    selection(context, depth=1)
    search = action(group, "search", "search keywords in document metadata")
    search.add_argument("query", nargs="?")
    search.add_argument("--content", action="store_true", help="also search the Markdown body")
    search.add_argument("--tag")
    search.add_argument("--type", choices=doc_network.TYPE_LABELS)
    search.add_argument("--status", choices=doc_network.STATUSES)
    search.add_argument("--relation", choices=doc_network.RELATION_LABELS)
    search.add_argument("--target", metavar="ID", help="filter outgoing relations by target ID")
    selection(search)
    document_links.register(group, action)
    docs = action(commands, "docs", "maintain project references").add_subparsers(dest="operation", required=True)
    document_links.register(docs, action)
    document_naming.register(docs, action)

    group = action(commands, "tag", "manage Markdown tag pages").add_subparsers(dest="operation", required=True)
    action(group, "list", "list known tags and their usage").add_argument("--limit", type=bounded(1, 500), default=25)
    action(group, "unused", "list retained unused tags").add_argument("--limit", type=bounded(1, 500), default=25)
    action(group, "create", "create a Markdown tag page", plan=True).add_argument("name")
    show = action(group, "show", "show a tag and its associated documents")
    show.add_argument("name")
    selection(show)
    sync_options(action(group, "sync", "synchronize tags, Markdown links and JSON views"))
    action(group, "validate", "validate tag pages and their documentation network without writing files")

    group = action(commands, "agent", "show instructions for a configured agent").add_subparsers(
        dest="operation", required=True,
    )
    action(group, "instructions", "select instructions for active modules").add_argument(
        "--agent", choices=("codex", "hermes"), required=True,
    )
    for name in ("list", "doctor", "show", "plan", "context"):
        select = action(group, name, f"{name} agent profiles or prepare a local execution plan")
        if name == "show":
            select.add_argument("name")
        if name in ("plan", "context"):
            select.add_argument("profile", nargs="?")
            select.add_argument("--workflow")
            select.add_argument("--model")
            select.add_argument("--mode", choices=agent_catalog.MODES)
            select.add_argument("--runtime", choices=agent_catalog.RUNTIMES)
            select.add_argument("--step")
            select.add_argument("--skill")
        if name == "context":
            seed = select.add_mutually_exclusive_group()
            seed.add_argument("--document")
            seed.add_argument("--tag")
            seed.add_argument("--query")
    for command, operations in {
        "skill": ("list", "show", "status", "validate", "doctor"),
        "workflow": ("list", "show", "plan", "validate"),
        "model": ("list", "show", "capabilities", "doctor"),
    }.items():
        group = action(commands, command, f"inspect or validate {command} contracts").add_subparsers(
            dest="operation", required=True,
        )
        for name in operations:
            select = action(group, name, f"{name} {command} contracts")
            if name in ("show", "plan", "capabilities") or (command, name) == ("model", "doctor"):
                select.add_argument("name")
            if name in ("status", "plan"):
                select.add_argument("--runtime", choices=agent_catalog.RUNTIMES)
            if name == "plan":
                select.add_argument("--step")
    group = action(commands, "vscode", "inspect workspace contributions").add_subparsers(
        dest="operation", required=True,
    )
    action(group, "plan", "list contributions from active modules")
    action(group, "export", "write a local VS Code workspace with the active contributions", plan=True)
    action(group, "git", "merge Git contributions into VS Code JSON/JSONC files", plan=True)
    action(group, "documentation", "merge documentation tasks into VS Code JSON/JSONC files", plan=True)
    action(group, "agents", "merge Skills and workflow tasks into VS Code JSON/JSONC files", plan=True)
    group = action(commands, "event", "inspect validation policies").add_subparsers(
        dest="operation", required=True,
    )
    action(group, "list", "list standard events and policies")
    action(group, "simulate", "simulate project policy for an event").add_argument("name")
    git_cli.register(commands, action)
    roadmap.register(commands, action)
    return root


def overrides(items: list[str]) -> dict:
    data = {}
    for item in items:
        key, separator, value = item.partition("=")
        if not separator or not re.fullmatch(r"globs|rules\.(?:default|MD[0-9]{3})", key):
            raise Error("Use --set globs=[...] or --set rules.MDNNN=true")
        parsed = parse_yaml(value, "--set")
        if key == "globs":
            data[key] = parsed
        else:
            data.setdefault("rules", {})[key.split(".")[1]] = parsed
    return data


def init(arguments) -> dict:
    raw = arguments.destination.absolute()
    dest = raw.parent.resolve() / raw.name
    project_id = arguments.id or re.sub(r"[^a-z0-9]+", "-", dest.name.lower()).strip("-")
    data = {
        "project_name": arguments.name or dest.name,
        "project_id": project_id,
        "description": arguments.description,
        "project_type": arguments.type,
        "languages": arguments.language,
    }
    template = arguments.template.absolute() if arguments.template is not None else None
    result = distribution.create(dest, data, template, arguments.ref, plan=arguments.plan)
    if arguments.setup and not arguments.plan:
        project = Project.load(dest, exact=True)
        with project.project_lock():
            result["setup"] = setup(project, modules.discover(project), plan=False)
    return result


def validate(project: Project, *, diagnose=False, contracts_only=False, changelog_ref=None,
             installation_project=None) -> dict:
    issues = []
    checks = ["project"]

    def inspect(code, operation):
        checks.append(code)
        try:
            return operation()
        except (Error, OSError, UnicodeError) as exc:
            message = str(exc) if isinstance(exc, Error) else "Required file could not be read"
            issues.append(documentation.issue(code, message))
            return None

    inspect("ownership", lambda: distribution.manifest(project))
    inspect("update-baseline", lambda: distribution.read_base(project))
    catalog = inspect("module-catalog", lambda: modules.discover(project))
    if catalog is not None:
        lock = inspect("lockfile", lambda: modules.lock_check(project, catalog))
        inspect("events", lambda: environment.events(project, catalog))
        inspect("agent-catalog", lambda: agent_catalog.Catalog(project, catalog))
        if lock is not None:
            for name in lock["modules"]:
                inspect(f"config-{name}", lambda: modules.effective(project, catalog, name))
                required = catalog[name].get("activation", {}).get("policy") == "required"
                if diagnose or (required and not contracts_only):
                    result = inspect(
                        f"run-{name}",
                        lambda: (run_tool if required else modules.diagnostics)(
                            modules.context(project, catalog, name, installation_project=installation_project)),
                    )
                    if result and not result["ok"]:
                        details = result.get("findings", []) or result.get("sources", [])
                        location = f" ({len(details)} findings; use 'blueprint module run {name}' for details)"
                        issues.append(documentation.issue("module-validation", f"{name} failed validation{location}"))
    validate_documents = project.data["validation"]["documents"]
    roadmap_result = inspect("roadmap", lambda: roadmap.validate(project, include_document_issues=False))
    if roadmap_result:
        issues.extend(item if "severity" in item else documentation.issue(
            item["code"], f"{item['id']}: {item['message']}", roadmap.source(project))
            for item in roadmap_result["issues"])
    inspect("docker", lambda: environment.docker_config(project))
    rules = inspect("git-policy", lambda: git_standard.policy(project))
    release_data = inspect("release-ledger", lambda: release_ledger.load(project))
    if rules is not None and release_data is not None and not contracts_only:
        if changelog_ref:
            details = inspect("release-changelog", lambda: changelog.scan(
                project, rules, at=git_standard.revision(project.root, changelog_ref)))
            if details is not None and not details["ok"]:
                issues.append(documentation.issue("changelog-incomplete", "Validate the changelog of the selected Git ref"))
        else:
            details = inspect("release-changelog", lambda: release_manager.changelog_view(project, rules))
            if details is not None and details["would_change"]:
                issues.append(documentation.issue("generated-changelog-drift", "Run blueprint changelog generate --apply"))
    if validate_documents:
        report = inspect("documentation", lambda: doc_network.maintain(doc_network.Network(project), "validate"))
        if report is not None:
            checks.extend(report["checks"])
            issues.extend(report["issues"])
    return emit_report(checks, issues)


def run_tool(context: modules.ModuleContext) -> dict:
    return {"lychee": external_tools.check_links,
            "markdownlint": modules.lint, "remote-workspace": modules.diagnostics}[context.name](context)


def setup(project: Project, catalog: dict, *, plan: bool) -> dict:
    modules.lock_check(project, catalog)
    contexts = [modules.context(project, catalog, name) for name in modules.selected(project, catalog)]
    previews = [{
        "installation": modules.install(context, plan=True),
        "configuration": modules.configure(project, catalog, context.name, None, plan=True),
    } for context in contexts]
    if plan:
        return {"plan": True, "modules": previews}
    results = []
    for context in contexts:
        installation = modules.install(context)
        configuration = modules.configure(project, catalog, context.name, None, plan=False)

        diagnostic = modules.diagnostics(context)
        results.append({"installation": installation, "configuration": configuration, "diagnostic": diagnostic})
    return {"ok": all(item["diagnostic"]["ok"] for item in results), "plan": False, "modules": results}


def run_module(arguments, project: Project, catalog: dict) -> dict:
    operation = arguments.operation
    if operation in {"versions", "compatibility"}:
        return release_manager.module_report(project, catalog)
    name = getattr(arguments, "name", None)
    if operation in ("list", "status"):
        return {"modules": modules.module_status(project, catalog, name)}
    if operation in ("enable", "disable"):
        enabled, mode = operation == "enable", getattr(arguments, "mode", None)
        return modules.set_enabled(project, catalog, name, enabled, mode, plan=arguments.plan)
    values = overrides(getattr(arguments, "set", []))
    if operation == "config":
        return modules.effective(project, catalog, name, values)
    if operation == "configure":
        return modules.configure(project, catalog, name, values, plan=arguments.plan)
    if operation == "uninstall":
        return modules.uninstall(project, catalog, name, plan=arguments.plan)
    context = modules.context(project, catalog, name, values)

    if operation in ("install", "update"):
        return modules.install(context, plan=arguments.plan)
    if operation == "doctor":
        return modules.diagnostics(context)
    return run_tool(context)


def run_catalog(arguments, project: Project, modules_catalog: dict) -> dict:
    catalog = agent_catalog.Catalog(project, modules_catalog)
    command, operation = arguments.command, arguments.operation
    kind = {"agent": "profiles", "skill": "skills", "workflow": "workflows", "model": "models"}[command]
    runtime = getattr(arguments, "runtime", None)
    if operation in ("list", "status"):
        status = catalog.skill_status(runtime) if kind == "skills" else {}
        return {kind: [
            {"id": name, "description": definition.get("description"),
             **({"active": status[name], "source": definition["source"], "owner": definition["owner"]}
                if kind == "skills" else {})}
            for name, definition in sorted(catalog.items[kind].items())
        ]}
    if operation in ("show", "capabilities") or (command, operation) == ("model", "doctor"):
        entry = catalog.get(kind, arguments.name)
        if operation == "capabilities":
            return {"id": arguments.name, "capabilities": entry["capabilities"], "evaluation": entry["evaluation"]}
        if operation == "doctor":
            return {"ok": True, "evaluation": entry["evaluation"], "configuration_valid": True}
        return {"id": arguments.name, **entry}
    if operation in ("validate", "doctor"):
        return {"ok": True, kind: len(catalog.items[kind])}
    if command == "workflow":
        return catalog.plan(workflow=arguments.name, runtime=runtime, step=arguments.step)
    return catalog.plan(
        profile=arguments.profile, workflow=arguments.workflow, runtime=runtime, mode=arguments.mode,
        model=arguments.model, step=arguments.step, skill=arguments.skill,
        context=operation == "context", document=getattr(arguments, "document", None),
        tag=getattr(arguments, "tag", None), query=getattr(arguments, "query", None),
    )


def execute(arguments) -> dict | str:
    command = arguments.command
    operation = getattr(arguments, "operation", None)
    plan = getattr(arguments, "plan", False) or getattr(arguments, "check", False)
    if command == "init":
        return init(arguments)
    origin = arguments.project or Path.cwd()
    project = Project.load(origin, exact=arguments.project is not None)
    writes_project = (
        command in ("setup", "update") or
        (command, operation) in {("doc", "new"), ("doc", "index"), ("doc", "sync"), ("doc", "sync-links"),
                                 ("tag", "sync"), ("tag", "create"), ("lock", "refresh"), ("vscode", "export"),
                                 ("vscode", "git"), ("vscode", "documentation"), ("vscode", "agents"),
                                 ("git", "hooks")} or
        (command == "module" and operation in ("enable", "disable", "install", "configure", "uninstall", "update")) or
        (command == "remote" and operation in ("init", "generate", "update", "connect", "disconnect"))
    )
    with project.project_lock() if writes_project and not plan else nullcontext():
        # Reload after taking the lock so concurrent CLI invocations cannot write stale metadata.
        if writes_project and not plan:
            project = Project.load(project.root, exact=True)
            distribution.manifest(project)
            if command != "update":
                modules.read_lock(project)
        if command in ("validate", "doctor"):
            return validate(project, diagnose=command == "doctor", contracts_only=getattr(arguments, "contracts_only", False),
                            changelog_ref=getattr(arguments, "changelog_ref", None))
        if command == "roadmap":
            return roadmap.execute(arguments, project)
        if command in ("git", "changelog", "audit", "release"):
            return git_cli.execute(arguments, project)
        if (command, operation) == ("vscode", "git"):
            return vscode_git.merge(project, plan=plan)
        if (command, operation) == ("vscode", "documentation"):
            return vscode_git.merge_documentation(project, plan=plan)
        if (command, operation) == ("vscode", "agents"):
            return vscode_git.merge_agents(project, plan=plan)
        if command == "update":
            source = arguments.template.absolute() if arguments.template is not None else None
            return distribution.updates(project, source, arguments.ref, plan=plan, preserve=arguments.preserve)
        if (command, operation) == ("doc", "new"):
            return documentation.new(project, arguments.type, arguments.title, arguments.summary, plan=plan)
        if command in ("doc", "docs") and operation == "links":
            return document_links.execute(arguments, project)
        if (command, operation) == ("docs", "naming"):
            return document_naming.execute(arguments, project)
        if command in ("doc", "tag"):
            return doc_network.execute(arguments, project)
        catalog = modules.discover(project)
        if command == "module":
            return run_module(arguments, project, catalog)
        if command == "remote":
            return remote_workspace.execute(arguments, project, catalog)
        if command == "status":
            return {
                "project": project.data["project"]["id"], "blueprint_version": project.version(),
                "cli_version": __version__, "modules": modules.module_status(project, catalog),
                "publication": project.data["publication"]["enabled"],
            }
        if command == "setup":
            return setup(project, catalog, plan=plan)
        if command == "lock":
            if operation == "check":
                return {"ok": True, "lock": modules.lock_check(project, catalog)}
            return modules.refresh(project, catalog, plan=plan)
        if command == "docker":
            if operation == "plan":
                return environment.docker_plan(project, catalog, arguments.target)
            if operation == "prompt":
                prompt = environment.docker_prompt(project, catalog, arguments.target, arguments.agent)
                return {"prompt": prompt} if arguments.json else prompt
            return environment.docker_action(project, catalog, arguments.target, operation, dry_run=plan)
        if (command, operation) == ("agent", "instructions"):
            return environment.agents(project, catalog, arguments.agent)
        if command in ("skill", "workflow", "agent", "model"):
            return run_catalog(arguments, project, catalog)
        if command == "vscode":
            return environment.vscode(project, catalog) if operation == "plan" else environment.vscode_export(
                project, catalog, plan=plan,
            )
        return environment.events(project, catalog, getattr(arguments, "name", None))


def human(value, indentation=0) -> str:
    if isinstance(value, dict):
        if not value:
            return "(none)"
        lines = []
        for key, item in value.items():
            label = key.replace("_", " ")
            if isinstance(item, (dict, list)) and item:
                lines.append(" " * indentation + label)
                lines.append(human(item, indentation + 2))
            else:
                lines.append(" " * indentation + f"{label}  {human(item)}")
        return "\n".join(lines)
    if isinstance(value, list):
        if not value:
            return "(none)"
        return "\n".join(
            " " * indentation + "- " + human(item, indentation + 2).lstrip()
            for item in value
        )
    if isinstance(value, bool):
        return "yes" if value else "no"
    return "(none)" if value is None else str(value)


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    # Keep --json available after a subcommand and reserve it before any '--' delimiter.
    values = list(sys.argv[1:] if argv is None else argv)
    end = values.index("--") if "--" in values else len(values)
    output_json = "--json" in values[:end]
    values = [value for index, value in enumerate(values) if value != "--json" or index >= end]
    arguments = parser().parse_args(values)
    arguments.json = output_json
    try:
        result = execute(arguments)
        if output_json:
            compact = (arguments.command in ("doc", "docs") and arguments.operation == "links"
                       and not getattr(arguments, "details", False)) or arguments.command == "changelog" and (
                arguments.operation == "record" and not (arguments.dry_run or arguments.details)
                or arguments.operation == "merge" and arguments.compact)
            sys.stdout.write(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n" if compact else json_text(result))
        elif arguments.command in ("doc", "tag") and arguments.operation != "links":
            print(doc_network.format_result(result, arguments, human))
        else:
            print(human(result))
        return 1 if isinstance(result, dict) and result.get("ok") is False else 0
    except (Error, OSError, UnicodeError, Timeout, subprocess.TimeoutExpired) as exc:
        if isinstance(exc, Error):
            message = str(exc)
        elif isinstance(exc, (Timeout, subprocess.TimeoutExpired)):
            message = "The operation timed out"
        else:
            message = f"Filesystem operation failed ({type(exc).__name__})"
        if arguments.command in ("validate", "doctor") or (
            arguments.command in ("doc", "tag") and arguments.operation == "validate"
        ):
            report = emit_report(["project"], [documentation.issue("invalid-project", message)])
            if output_json:
                sys.stdout.write(json_text(report))
            else:
                print(human(report), file=sys.stderr)
        elif output_json:
            result = {"ok": False, "error": message}
            if isinstance(exc, Error) and exc.result:
                result["details"] = exc.result
            sys.stdout.write(json_text(result))
        else:
            print(f"blueprint: {message}", file=sys.stderr)
        return 1
