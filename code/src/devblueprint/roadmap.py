"""Project-owned roadmap planning and bounded documentation context."""

from __future__ import annotations

from codecs import getincrementaldecoder
from collections import defaultdict
from copy import copy
from graphlib import CycleError, TopologicalSorter

from . import changelog, doc_sections, git_standard, lifecycle, release_ledger, release_manager, versions
from . import lifecycle_migration, prompt_records, roadmap_structure
from .core import Error, Project, check, parse_yaml, read_yaml


DONE = {"implemented", "tested", "audited", "validated", "integrated"}
READY = {"planned", "prepared", "in-progress"}
PRIORITY = {"essential": 0, "important": 1, "optional": 2}
CONTEXT_BYTES = 8192


def source(project: Project) -> str:
    return f"{project.logical('configuration')}/roadmap.yml"


def legacy_changes_root(project: Project, rules: git_standard.Policy | None = None) -> str:
    return (rules or git_standard.policy(project)).data["release"].get("openspec_changes") or "openspec/changes"


def register(commands, action):
    group = action(commands, "roadmap", "inspect the project roadmap")
    operations = group.add_subparsers(dest="operation", required=True)
    for name in ("status", "list", "next", "versions", "validate"):
        action(operations, name, f"roadmap {name}")
    for name in ("show", "dependencies", "changes", "prompt"):
        sub = action(operations, name, f"roadmap {name}")
        sub.add_argument("id")
        if name == "prompt":
            sub.add_argument("--mode", choices=("autonomous", "guided", "constrained"), default="guided")
    context = action(operations, "context", "read the targeted native feature context")
    context.add_argument("id")
    context.add_argument("--purpose", choices=("start", "resume"), default="start")
    lifecycle.register(operations, action)
    prompt_records.register(operations, action)
    lifecycle_migration.register(operations, action)
    migrate = action(operations, "migrate-structure", "preview or apply canonical roadmap definitions")
    migrate.add_argument("--apply", action="store_true")
    roadmap_structure.register(operations, action)


class Roadmap:
    def __init__(self, project: Project, *, at: str | None = None, rules: git_standard.Policy | None = None):
        self.project = project
        path = project.path(source(project))
        snapshot = changelog.snapshot(project.root, at, source(project)) if at else None
        self.configured = snapshot is not None if at else path.exists()
        if self.configured:
            self.data = parse_yaml(snapshot, source(project)) if at else read_yaml(path)
        else:
            self.data = {"milestones": {}, "features": {}, "versions": {}}
        self.at = at
        self.native = isinstance(self.data, dict) and self.data.get("schema_version") == 2
        if self.native:
            self.data = roadmap_structure.load(project, self.data, at)
        if self.configured:
            check("roadmap", self.data, source(project))
        self.milestones = self.data["milestones"]
        self.features = self.data["features"]
        self.releases = self.data["versions"]
        self.load_legacy_associations(rules)

    def load_legacy_associations(self, rules=None):
        self.associations = defaultdict(list)
        for key, row in self.features.items():
            for name in row.get("changes", []):
                self.associations[name].append(key)
        self.locations = {}
        if self.associations:
            folder = legacy_changes_root(self.project, rules)
            self.locations = release_manager.openspec_locations(self.project, folder, self.associations, at=self.at)

    def changes(self, key: str) -> list[dict]:
        result = []
        for name in self.features[key].get("changes", []):
            paths = self.locations.get(name, [])
            item = {"id": name, "features": sorted(self.associations[name])}
            if len(paths) == 1:
                directory, item["state"] = paths[0]
                item["path"] = directory + "/proposal.md"
            else:
                item.update(state="ambiguous" if paths else "missing", matches=[path for path, _ in paths])
            result.append(item)
        return result

    def issues(self) -> list[dict]:
        issues = []

        def error(key, message):
            issues.append({"id": key, "code": "invalid-roadmap", "message": message})

        if (key := self.data.get("current_milestone")) and key not in self.milestones:
            error(key, "Current milestone is not declared")
        for group in (self.milestones, self.features, self.releases):
            graph = TopologicalSorter()
            for key, row in group.items():
                dependencies = row.get("depends_on", [])
                if group is self.features and row.get("derived_from"):
                    dependencies = [*dependencies, row["derived_from"]]
                graph.add(key, *dependencies)
                for dependency in dependencies:
                    if dependency not in group:
                        error(key, f"Unknown dependency {dependency}")
                for reference in [*row.get("documents", []), *row.get("evidence", []), *row.get("migrations", [])]:
                    try:
                        if self.at:
                            relative = self.project.path(reference).relative_to(self.project.root).as_posix()
                            if changelog.snapshot_bytes(self.project.root, self.at, relative) is None:
                                raise Error(f"Missing file: {reference}")
                        else:
                            self.project.require(reference)
                    except Error as exc:
                        error(key, str(exc))
            try:
                graph.prepare()
            except CycleError as exc:
                error(exc.args[1][0], "Dependency cycle: " + " -> ".join(exc.args[1]))
        overviews = set()
        for key, item in self.milestones.items():
            if overview := item.get("overview"):
                if overview in overviews or not overview.startswith(self.project.logical("documentation") + "/"):
                    error(key, "A milestone overview must be a distinct document under the documentation path")
                if overview not in item.get("documents", []):
                    error(key, "The overview must be listed among the milestone documents")
                overviews.add(overview)
            target = item.get("target")
            if target:
                release = self.releases.get(target, {})
                if release.get("milestone") != key or release.get("kind") != "major":
                    error(key, f"Expected a major release for this milestone at {target}")
            previous = item.get("previous_major")
            if previous and (not target or versions.require(previous) >= versions.require(target)
                             or versions.require(previous).minor or versions.require(previous).patch):
                error(key, "The previous major must precede the target")
        for value, item in self.releases.items():
            target = versions.require(value)
            if item["milestone"] not in self.milestones:
                error(value, f"Unknown milestone {item['milestone']}")
            if versions.kind(target).lower() != item["kind"]:
                error(value, "Release type does not match the target number")
            for dependency in item.get("depends_on", []):
                if versions.require(dependency) >= target:
                    error(value, f"Release dependency must precede {value}: {dependency}")
        for key, item in self.features.items():
            parent = key.rsplit("-", 1)[0]
            if parent not in self.milestones:
                error(key, f"Unknown milestone {parent}")
            targets = item["targets"]
            if targets != sorted(targets, key=versions.require):
                error(key, "Delivery targets must be in ascending order")
            for value in targets:
                if self.releases.get(value, {}).get("milestone") != parent:
                    error(key, f"Target {value} is missing from milestone {parent}")
            for change in self.changes(key):
                if change["state"] in {"missing", "ambiguous"}:
                    error(key, f"OpenSpec change {change['id']}: {change['state']}")
        return issues

    def document_views(self) -> dict[str, str]:
        views = {}
        label = doc_sections.text_label
        for key, row in self.milestones.items():
            if not (path := row.get("overview")):
                continue
            audit_level = f"Audit **{row['audit']}**"
            if target := row.get("target"):
                audit_level = f"Cible majeure **{target}** · " + audit_level
            lines = ["## Planification", "", label(row["objective"]), "", label(row["final_value"]), "",
                     audit_level, ""]
            if dependencies := row.get("depends_on"):
                links = [doc_sections.link(path, self.milestones[item]["overview"])
                         if self.milestones[item].get("overview") else item for item in dependencies]
                lines += ["Jalons préalables · " + ", ".join(links), ""]
            lines += ["### Critères de clôture", "", *["- " + label(item) for item in row["criteria"]],
                      "", "### Risques", "", *["- " + label(item) for item in row["risks"]],
                      "", "### Versions cibles", ""]
            for value, release in sorted(self.releases.items(), key=lambda item: versions.require(item[0])):
                if release["milestone"] == key:
                    lines.append(f"- **{value}** · " + label(release["objective"]))
            lines += ["", "### Fonctionnalités", "",
                      "| ID | Périmètre | Cibles | Prérequis | Critères |",
                      "| --- | --- | --- | --- | --- |"]
            for feature in self.features_for(key):
                item = self.features[feature]
                links = [doc_sections.link(path, c["path"]) for c in self.changes(feature)]
                scope = ". ".join(label(entry).rstrip(".") for entry in item["scope"])
                if links:
                    scope += " · " + ", ".join(links)
                targets = ", ".join(item["targets"]) or "À attribuer"
                dependencies = ", ".join(item.get("depends_on", [])) or "—"
                criteria = " ".join(label(criterion) for criterion in item["criteria"])
                heading = doc_sections.link(path, roadmap_structure.definition(self.project, feature)) if self.native else feature
                lines.append(f"| {heading} | {scope} | {targets} | {dependencies} | {criteria} |")
            views[path] = "\n".join(lines)
        return views

    def features_for(self, milestone: str) -> list[str]:
        return sorted(key for key in self.features if key.rsplit("-", 1)[0] == milestone)

    def resolve_id(self, key: str | None) -> str | None:
        if not self.native or not key:
            return key
        canonical = prompt_records.canonical_or_legacy_scope(key)
        return canonical if canonical in self.milestones or canonical in self.features else key

    def with_planning(self, kind: str, key: str, planning: dict) -> Roadmap:
        group = roadmap_structure.GROUPS.get(kind)
        if not self.native or group is None or key not in self.data[group]:
            raise Error("Planning can only be edited on a canonical roadmap definition")
        projected = copy(self)
        projected.data = self.data | {group: self.data[group] | {key: planning}}
        check("roadmap", projected.data)
        setattr(projected, group, projected.data[group])
        projected.load_legacy_associations()
        return projected

    def blockers(self, key: str) -> dict:
        item = self.features[key]
        parent = self.milestones[key.rsplit("-", 1)[0]]
        return {
            "milestones": [d for d in parent.get("depends_on", []) if self.milestones[d]["state"] not in
                           {"audited", "validated", "integrated"}],
            "features": [d for d in item.get("depends_on", []) if self.features[d]["state"] not in DONE],
        }

    def delivery_blockers(self, key: str) -> dict:
        item = self.features[key]
        blockers = self.blockers(key)
        blockers["features"] = [dep for dep in item.get("depends_on", [])
                                if self.features[dep]["state"] not in {"validated", "integrated"}]
        return blockers | {
            "acceptance": [] if item["state"] in {"validated", "integrated"} else [item["state"]],
            "evidence": [field for field in ("scope", "criteria", "documents", "evidence") if not item.get(field)],
        }

    def next(self) -> dict:
        milestone = self.data.get("current_milestone")
        if not milestone:
            milestone = next((key for key, row in sorted(self.milestones.items())
                              if row["state"] not in {"validated", "integrated", "abandoned", "deferred"}), None)
        candidates = []
        blocked = []
        for key in self.features_for(milestone) if milestone else []:
            item = self.features[key]
            if item["state"] not in READY | {"blocked", "deferred"}:
                continue
            row = {"id": key, "name": item["name"], "state": item["state"], "priority": item["priority"],
                   "targets": item["targets"], "changes": self.changes(key), "audit": item["audit"],
                   "blockers": self.blockers(key)}
            if item["state"] not in READY or any(row["blockers"].values()):
                blocked.append(row)
            else:
                candidates.append(row)
        candidates.sort(key=lambda row: (PRIORITY[row["priority"]], row["state"] != "in-progress", row["id"]))
        targets = candidates[0]["targets"] if candidates else []
        return {"ok": True, "milestone": milestone, "target": targets[0] if targets else None,
                "ready": candidates, "blocked": blocked, "order": "priority, work in progress, identifier"}

    def publication(self, key: str) -> list[str]:
        rules = git_standard.policy(self.project)
        if git_standard.query(self.project.root, "rev-parse", "--show-toplevel").returncode:
            return []
        sequence = release_manager.sequence(self.project, rules)
        published = release_manager.published_records(self.project, rules, sequence)
        def contains(record):
            return any(self.resolve_id(feature) == key for feature in record.get("features", []))

        return sorted((value for value, record in published.items() if contains(record)), key=versions.require, reverse=True)

    def context(self, requested: str, purpose: str) -> dict:
        if self.native:
            return roadmap_structure.context(self, requested, purpose)
        keys = [requested] if requested in self.features else sorted(
            key for key in self.features if key.rsplit("-", 1)[1] == requested)
        if not keys:
            return {"ok": False, "issues": [{"code": "unknown-feature", "id": requested}]}
        if len(keys) != 1:
            return {"ok": False, "issues": [{"code": "ambiguous-feature", "ids": keys}]}
        key = keys[0]
        _, feature = key.rsplit("-", 1)
        row = self.features[key]
        base = prompt_records.folder(self.project, key)
        selected = (("definition", feature), ("prompt", "PROMPT")) if purpose == "start" else (
            ("prompt", "PROMPT"), ("progress", "PROGRESS"))
        indexed, issues = lifecycle.records(self.project)
        if issues:
            return {"ok": False, "issues": issues}
        documents, missing = [], []
        for kind, stem in selected:
            record = indexed.get(key if kind == "definition" else f"{key}:{stem}")
            relative = f"{self.project.logical('documentation')}/{record[0]}" if record else f"{base}/{stem}.md"
            path = self.project.path(relative)
            if not path.exists():
                missing.append(kind)
                continue
            if not path.is_file():
                raise Error(f"Expected a context document: {relative}")
            with path.open("rb") as stream:
                content = stream.read(CONTEXT_BYTES + 1)
            truncated = len(content) > CONTEXT_BYTES
            try:
                text = getincrementaldecoder("utf-8-sig")().decode(content[:CONTEXT_BYTES], final=not truncated)
            except UnicodeDecodeError:
                raise Error(f"Context document must be UTF-8: {relative}") from None
            documents.append({"kind": kind, "path": relative, "text": text, "truncated": truncated})
        result = {"ok": True, "id": key, "milestone": milestone, "state": row["state"], "purpose": purpose,
                  "documents": documents, "missing": missing}
        if purpose == "start":
            result.update(objective=row["objective"], criteria=row["criteria"], blockers=self.blockers(key),
                          legacy_changes=self.changes(key))
        return result

    def prompt(self, key: str, mode: str) -> str:
        item = self.features[key]
        milestone = key.rsplit("-", 1)[0]
        lines = [f"# {key} — {item['name']}", "", item["objective"], "",
                 f"- Jalon {milestone} — {self.milestones[milestone]['name']}",
                 f"- Mode {mode}. Appliquer les permissions et limites effectives du runtime.",
                 "- Cibles " + (", ".join(item["targets"]) or "à décider"), f"- Audit {item['audit']}",
                 f"- Compatibilité {item['compatibility']}",
                 "- Skills blueprint-roadmap, blueprint-feature et blueprint-testing."]
        for label, values in (
            ("Périmètre", item["scope"]), ("Hors périmètre", item.get("excludes", [])),
            ("Dépendances", item.get("depends_on", [])), ("Documents", item.get("documents", [])),
            ("Références héritées", [f"{c['id']} ({c['state']}) — {c['path']}" for c in self.changes(key)]),
            ("Critères d’acceptation", item["criteria"]),
        ):
            if values:
                lines += ["", f"## {label}", "", *[f"- {value}" for value in values]]
        lines += ["", "## Vérification", "",
                  "Lire le contexte natif avec blueprint roadmap context et tirer les tests des critères d’acceptation.",
                  "Exécuter les validations du projet et consigner les preuves sur le candidat.",
                  "Demander l’arbitrage prévu par le mode et la validation humaine avant toute release."]
        return "\n".join(lines) + "\n"


def validate(project: Project, *, include_document_issues=True) -> dict:
    roadmap = Roadmap(project)
    issues = roadmap.issues()
    indexed, found = lifecycle.records(project)
    if include_document_issues:
        issues.extend(found)
    issues.extend(lifecycle.project_issues(roadmap, indexed))
    coverage = {"milestones": len(roadmap.milestones), "features": len(roadmap.features),
                "definitions": sum("planning" in data for _, data in indexed.values()),
                "subtasks": sum(data["type"] == "subtask" for _, data in indexed.values())}
    return {"ok": not issues, "configured": roadmap.configured, "coverage": coverage, "issues": issues}


def execute(arguments, project: Project) -> dict | str:
    operation = arguments.operation
    if operation == "validate":
        return validate(project)
    if operation == "migrate-structure":
        if arguments.apply:
            with project.project_lock():
                return roadmap_structure.migrate(Roadmap(project), apply=True)
        return roadmap_structure.migrate(Roadmap(project), apply=False)
    if operation == "add":
        if arguments.apply:
            with project.project_lock():
                return roadmap_structure.add(Roadmap(project), arguments)
        return roadmap_structure.add(Roadmap(project), arguments)
    if operation == "record-prompt":
        def record():
            indexed, issues = lifecycle.records(project)
            if issues:
                return {"ok": False, "issues": issues}
            return prompt_records.execute(arguments, Roadmap(project), indexed)

        if arguments.apply:
            with project.project_lock():
                return record()
        return record()
    if operation in {"create", "get", "schema", "export", "set", "migration"}:
        service = lifecycle_migration if operation == "migration" else lifecycle
        if getattr(arguments, "apply", False):
            with project.project_lock():
                return service.execute(arguments, Roadmap(project))
        return service.execute(arguments, Roadmap(project))
    roadmap = Roadmap(project)
    issues = roadmap.issues()
    if issues:
        return {"ok": not issues, "configured": roadmap.configured, "issues": issues}
    if not roadmap.configured:
        return {"ok": True, "configured": False, "path": source(project)}
    if operation == "status":
        rules = git_standard.policy(project)
        return {"ok": True, "configured": True, "vision": roadmap.data["vision"],
                "product_version": changelog.version(project.root, rules, git_standard.query(
                    project.root, "rev-parse", "--verify", "HEAD").stdout.strip() or None)[0],
                "installed_blueprint": project.version(), **roadmap.next()}
    if operation == "list":
        return {"ok": True, "milestones": [{"id": key, "name": row["name"], "state": row["state"],
                "target": row.get("target"), "features": roadmap.features_for(key)}
                for key, row in sorted(roadmap.milestones.items())]}
    if operation == "versions":
        ledger = release_ledger.load(project) or {}
        published = set()
        if not git_standard.query(project.root, "rev-parse", "--show-toplevel").returncode:
            rules = git_standard.policy(project)
            published = set(release_manager.published_records(project, rules, release_manager.sequence(project, rules)))
        deliveries = {value: {"milestone": record["milestone"],
                              "kind": versions.kind(versions.require(value)).lower(), "features": record["features"]}
                      for value, record in ledger.get("versions", {}).items() if record.get("allocation")}
        membership = defaultdict(list)
        for key, item in sorted(roadmap.features.items()):
            for value in item["targets"]:
                membership[value].append(key)
        deliveries.update({value: record | {"features": membership[value]} for value, record in roadmap.releases.items()})
        for value, item in deliveries.items():
            record = ledger.get("versions", {}).get(value, {})
            item["status"] = ("published" if value in published else "publication-unverified"
                              if record.get("status") == "published" else record.get("status", item.get("status")))
            item["deployed"] = value in ledger.get("deployments", {})
            item["published"] = value in published
        return {"ok": True, "versions": [{"version": value, **deliveries[value]}
                for value in sorted(deliveries, key=versions.require)]}
    if operation == "next":
        return roadmap.next()
    if operation == "context":
        return roadmap.context(arguments.id, arguments.purpose)
    key = arguments.id
    if roadmap.native and prompt_records.SCOPE.fullmatch(key):
        key = prompt_records.normalize_scope(key)
    if key in roadmap.milestones and operation in {"show", "dependencies"}:
        item = roadmap.milestones[key]
        if operation == "dependencies":
            return {"ok": True, "id": key, "dependencies": item.get("depends_on", [])}
        return {"ok": True, "id": key, **item, "features": roadmap.features_for(key)}
    if key not in roadmap.features:
        raise Error(f"Unknown roadmap feature: {key}")
    if operation == "changes":
        return {"ok": True, "id": key, "changes": roadmap.changes(key)}
    if operation == "dependencies":
        return {"ok": True, "id": key, "dependencies": roadmap.features[key].get("depends_on", []),
                "blockers": roadmap.blockers(key)}
    if operation == "prompt":
        prompt = roadmap.prompt(key, arguments.mode)
        return {"ok": True, "prompt": prompt} if arguments.json else prompt
    return {"ok": True, "id": key, **roadmap.features[key], "openspec": roadmap.changes(key),
            "published_in": roadmap.publication(key)}
