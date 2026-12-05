"""Navigation and generated views over DevBlueprint's Markdown metadata."""

import hashlib
import json
import os
import tempfile
from collections import defaultdict, deque
from dataclasses import dataclass
from io import BytesIO
from itertools import islice
from pathlib import Path
from urllib.parse import quote, urlsplit

from . import doc_sections, roadmap
from .core import Error, Project, atomic_write, bundled, check, emit_report, json_text, parse_yaml, yaml_text
from .documentation import CHECKS, TYPES, front_matter, issue, legacy_payload_size, read_front_matter, scan, tag_name


RELATION_LABELS = {
    "relates_to": "Associé à",
    "depends_on": "Dépend de",
    "supersedes": "Remplace",
    "implements": "Implémente",
    "validates": "Valide",
}
STATUSES = ("draft", "proposed", "approved", "implemented", "superseded", "archived", "active")
TYPE_LABELS = {
    "architecture": "Architecture",
    "design": "Design",
    "decision": "Décisions",
    "discussion": "Discussions",
    "guide": "Guides",
    "reference": "Références",
    "review": "Audits et revues",
    "milestone": "Jalons",
    "feature": "Fonctionnalités",
    "subtask": "Sous-tâches",
    "specification": "Spécifications",
    "request": "Demandes utilisateur",
    "prompt": "Prompts de développement",
    "prompt_fragment": "Fragments de prompts",
    "prompt_synthesis": "Synthèses de prompts",
    "technical_design": "Conceptions techniques",
    "progress": "Suivi de progression",
    "audit": "Audits du cycle de développement",
    "tests": "Campagnes de tests",
    "validation": "Validations",
    "migration_report": "Rapports de migration",
}
NETWORK_CHECKS = [*CHECKS, "tag-pages", "generated-markdown", "documentation-index"]
CACHE_PATH = ".local/documentation-sync.json"
# Bump whenever a change to the renderer may invalidate previously verified Markdown.
CACHE_VERSION = 4


class Network:
    def __init__(self, project: Project):
        self.project = project
        self.doc_root = project.logical("documentation")
        self.settings = project.data.get("documentation", {})
        destinations = self.settings.get("external_projects", {})
        for namespace in destinations.values():
            for url in namespace.values():
                try:
                    endpoint = urlsplit(url)
                    if (endpoint.scheme != "https" or not endpoint.hostname or endpoint.username is not None
                            or endpoint.query or endpoint.fragment
                            or any(character.isspace() or ord(character) < 32 or character in "<>\\`" for character in url)):
                        raise ValueError
                except ValueError:
                    raise Error("External document destinations require HTTPS URLs without credentials, queries or fragments") from None
        project_id = project.data["project"]["id"]
        tag_paths = []
        self.headers = {}
        scanned, self.issues = scan(project.path(self.doc_root), project_id, tag_paths=tag_paths,
                                   headers=self.headers,
                                   external_targets=destinations,
                                   strict_external=self.settings.get("strict_external", False))
        self.documents, self.tags = {}, {}
        self.members = defaultdict(list)
        for document_id, (relative, data) in sorted(scanned.items()):
            outgoing = []
            for relation in data["relations"]:
                relation_project = relation.get("project", project_id)
                resolved = relation_project == project_id and relation["target"] in scanned
                edge = {"type": relation["type"], "target": relation["target"], "resolved": resolved}
                if relation_project != project_id:
                    edge["project"] = relation_project
                    destination = destinations.get(relation_project, {}).get(relation["target"])
                    if destination:
                        edge.update(resolved=True, url=destination)
                if edge not in outgoing:
                    outgoing.append(edge)
            self.documents[document_id] = {
                "id": document_id, "path": f"{self.doc_root}/{relative}", "type": data["type"],
                "title": data["title"], "summary": data["summary"], "status": data["status"],
                "archived": data["status"] == "archived" or relative.split("/")[0] == "archive",
                "tags": data["tags"], "outgoing": outgoing, "incoming": [],
            }
            for name in data["tags"]:
                self.members[name].append(document_id)
        self.label_paths = defaultdict(set)
        for document in self.documents.values():
            path = document["path"]
            self.label_paths[doc_sections.reference_label(path).casefold()].add(path)
        for document in self.documents.values():
            for edge in document["outgoing"]:
                if edge["resolved"] and "project" not in edge:
                    self.documents[edge["target"]]["incoming"].append({"source": document["id"], "type": edge["type"]})
        for path, relative in tag_paths:
            self.read_tag(path, relative)

    def read_tag(self, path: Path, relative: str) -> None:
        try:
            name = tag_name(path.stem)
            if relative != f"tags/{name}.md":
                raise Error("Expected a tag page at tags/<name>.md")
            header = front_matter(path)
            if header is None:
                raise Error("Tag pages require YAML front matter")
            data = parse_yaml(header, "tag front matter")
            check("tag", data)
            if data["name"] != name or data["id"] != f"TAG-{name}":
                raise Error("Tag name and ID must match its file")
            self.headers[relative] = header
            self.tags[name] = {**data, "path": f"{self.doc_root}/{relative}"}
        except (Error, OSError, UnicodeError) as exc:
            self.issues.append(issue("tag-page-invalid", str(exc) if isinstance(exc, Error) else
                                     "Tag page could not be read", relative))

    def require_valid(self) -> None:
        report = emit_report([*CHECKS, "tag-pages"], self.issues)
        if not report["ok"]:
            raise Error("Resolve document and tag metadata errors before navigating", result=report)

    def document(self, document_id: str) -> dict:
        if document_id not in self.documents:
            raise Error("Document ID was not found")
        return self.documents[document_id]

    def tag_info(self, name: str, tags: dict | None = None) -> dict:
        tags = self.tags if tags is None else tags
        page = tags.get(name)
        ids = self.members.get(name, [])
        return {
            "id": f"TAG-{name}", "name": name, "title": page["title"] if page else tag_title(name),
            "summary": page["summary"] if page else "", "path": page["path"] if page else None,
            "documents": ids, "unused": not ids,
        }

    def index(self, tags: dict | None = None) -> dict:
        tags = self.tags if tags is None else tags
        result = {
            "schema_version": 1, "documents": self.documents,
            "tags": {name: self.tag_info(name, tags) for name in sorted(tags.keys() | self.members.keys())},
        }
        check("documentation-index", result)
        return result

    def document_link(self, source: str, document_id: str) -> str:
        document = self.documents[document_id]
        destination = document["path"]
        stem = doc_sections.reference_label(destination)
        label = doc_sections.reference_label(destination, self.label_paths[stem.casefold()])
        return doc_sections.link(source, destination, label)

    def sections(self, document: dict, tags: dict) -> dict:
        source = document["path"]
        links = []
        for name in document["tags"]:
            if name in tags:
                tag = tags[name]
                links.append(f"- {doc_sections.link(source, tag['path'])}")
        rows = []
        for edge in document["outgoing"]:
            if "url" in edge:
                url = quote(edge["url"], safe=":/%[]@!$&'()*+,;=-._~")
                destination = f"[{edge['project']}/{edge['target']}](<{url}>)"
            elif edge["resolved"]:
                destination = self.document_link(source, edge["target"])
            else:
                destination = f"\x60{edge['project']}/{edge['target']}\x60 (externe)"
            rows.append(f"| {RELATION_LABELS[edge['type']]} | {destination} |")
        sections = {
            "tags": "\n".join(["## Tags", "", *links]) if links else None,
            "relations": "\n".join(["## Relations documentaires", "", "| Relation | Document |",
                                    "| --- | --- |", *rows]) if rows else None,
        }
        backlinks = document["incoming"] if self.settings.get("markdown_backlinks", False) else []
        rows = [f"| {RELATION_LABELS[edge['type']]} | {self.document_link(source, edge['source'])} |"
                for edge in backlinks]
        sections["backlinks"] = "\n".join(["## Références entrantes", "", "| Relation | Document |",
                                            "| --- | --- |", *rows]) if rows else None
        return sections

    def tag_section(self, tag: dict) -> dict:
        show_summaries = self.settings.get("tag_summaries", True)
        members = self.members.get(tag["name"], [])
        limit = self.settings.get("tag_index_limit", 100)
        groups = defaultdict(list)
        for document_id in members[:limit]:
            groups[self.documents[document_id]["type"]].append(document_id)
        lines = ["## Documents associés"]
        for kind, label in TYPE_LABELS.items():
            if not groups[kind]:
                continue
            lines.extend(("", f"### {label}", ""))
            for document_id in groups[kind]:
                lines.append(f"- {self.document_link(tag['path'], document_id)}")
                if show_summaries:
                    lines.extend(doc_sections.summary_lines(self.documents[document_id]["summary"]))
        if len(lines) == 1:
            lines.extend(("", "Aucun document associé."))
        if len(members) > limit:
            lines.extend(("", f"{len(members) - limit} document(s) supplémentaire(s). "
                          f"Consultez `blueprint tag show {tag['name']}`."))
        return {"tag-index": "\n".join(lines)}

    def search(self, arguments) -> dict:
        words = (arguments.query or "").casefold().split()
        if arguments.tag is not None:
            tag_name(arguments.tag)
        if not (words or arguments.tag or arguments.type or arguments.status or arguments.target or arguments.relation):
            raise Error("Search requires keywords or a filter")
        if arguments.content and not words:
            raise Error("Content search requires keywords")
        seeds = (key for key, document in self.documents.items() if self.matches(document, words, arguments))
        return self.selection(seeds=seeds, limit=arguments.limit, include_archived=arguments.include_archived)

    def matches(self, document: dict, words: list[str], arguments) -> bool:
        if (arguments.tag and arguments.tag not in document["tags"]
                or arguments.type and arguments.type != document["type"]
                or arguments.status and arguments.status != document["status"]
                or not arguments.include_archived and document["archived"]):
            return False
        if (arguments.relation or arguments.target) and not any(
            (not arguments.relation or edge["type"] == arguments.relation)
            and (not arguments.target or edge["target"] == arguments.target)
            for edge in document["outgoing"]
        ):
            return False
        fields = " ".join([document["id"], document["title"], document["summary"], document["type"],
                           document["status"], *document["tags"]]).casefold()
        if arguments.content and any(word not in fields for word in words):
            path = self.project.require(document["path"])
            with path.open(encoding="utf-8-sig") as file:
                next(file)
                for line in file:
                    if line.rstrip("\r\n") == "---":
                        break
                fields += "\n" + file.read().casefold()
        return all(word in fields for word in words)

    def selection(self, *, document_id=None, name=None, seeds=(), depth=0, limit=10,
                  include_archived=False, direction="both", relations=None) -> dict:
        reason = {"kind": "search"}
        if document_id:
            self.document(document_id)
            seeds = [document_id]
            reason = {"kind": "id"}
        elif name is not None:
            tag_name(name)
            if name not in self.tags and name not in self.members:
                raise Error("Tag was not found")
            seeds = self.members.get(name, [])
            reason = {"kind": "tag", "tag": name}
        eligible = (key for key in seeds if include_archived or key == document_id or
                    not self.documents[key]["archived"])
        queue = deque((key, 0, reason) for key in islice(eligible, limit + 1))
        seen = {key for key, _, _ in queue}
        results = []
        while queue and len(results) < limit:
            key, distance, why = queue.popleft()
            document = self.documents[key]
            results.append({**excerpt(document), "depth": distance, "reason": why})
            if distance < depth:
                for neighbor, edge in self.neighbors(document, direction):
                    if len(results) + len(queue) > limit:
                        break
                    if (neighbor in seen or (relations and edge["type"] not in relations)
                            or (not include_archived and self.documents[neighbor]["archived"])):
                        continue
                    seen.add(neighbor)
                    queue.append((neighbor, distance + 1, {"kind": "relation", "via": key, **edge}))
        selected = {item["id"] for item in results}
        edges = list(islice(({"source": key, "target": edge["target"], "type": edge["type"]}
                             for key in sorted(selected) for edge in self.documents[key]["outgoing"]
                             if edge["resolved"] and "project" not in edge and edge["target"] in selected
                             and (not relations or edge["type"] in relations)), limit + 1))
        return {"documents": results, "edges": edges[:limit],
                "truncated": bool(queue) or len(edges) > limit}

    @staticmethod
    def neighbors(document: dict, direction: str):
        if direction != "incoming":
            for edge in document["outgoing"]:
                if edge["resolved"] and "project" not in edge:
                    yield edge["target"], {"type": edge["type"], "direction": "outgoing"}
        if direction != "outgoing":
            for edge in document["incoming"]:
                yield edge["source"], {"type": edge["type"], "direction": "incoming"}


def excerpt(document: dict) -> dict:
    return {key: value for key, value in document.items() if key not in {"incoming", "outgoing"}}


def tag_title(name: str) -> str:
    return name.replace("-", " ").title()


def new_tag(network: Network, name: str) -> tuple[dict, bytes]:
    data = {"schema_version": 1, "id": f"TAG-{name}", "type": "tag", "name": name,
            "title": tag_title(name), "summary": ""}
    check("tag", data)
    relative = f"{network.doc_root}/tags/{name}.md"
    if network.project.path(relative).exists():
        raise Error(f"Tag path already exists: {relative}")
    # The shipped template has no project-specific data.
    asset = ".blueprint/templates/tag.md"
    installed = network.project.path(asset)
    template = (installed if installed.exists() else bundled(asset)).read_text(encoding="utf-8")
    page = {**data, "path": relative}
    text = f"---\n{yaml_text(data)}---\n\n" + template.replace("{{title}}", data["title"])
    rendered, _ = doc_sections.render(text, network.tag_section(page))
    return page, rendered.encode("utf-8")


@dataclass
class Change:
    relative: str
    before: bytes | None
    after: bytes


def apply(project: Project, changes: list[Change]) -> None:
    applied = []
    try:
        for change in changes:
            path = project.path(change.relative)
            if change.before is None:
                path.parent.mkdir(parents=True, exist_ok=True)
                file = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
                temporary = Path(file.name)
                try:
                    with file:
                        file.write(change.after)
                    # Windows rename fails if the destination exists. Unix rename
                    # replaces it, so publish the completed file with a hard link.
                    if os.name == "nt":
                        temporary.rename(path)
                    else:
                        os.link(temporary, path)
                    applied.append(change)
                finally:
                    temporary.unlink(missing_ok=True)
            else:
                if path.read_bytes() != change.before:
                    raise Error(f"File changed during synchronization: {change.relative}")
                atomic_write(path, change.after)
                applied.append(change)
    except (Error, OSError) as exc:
        unresolved = []
        for change in reversed(applied):
            try:
                path = project.path(change.relative)
                if path.read_bytes() != change.after:
                    unresolved.append(change.relative)
                elif change.before is None:
                    path.unlink()
                else:
                    atomic_write(path, change.before)
            except (Error, OSError):
                unresolved.append(change.relative)
        if unresolved:
            raise Error("Synchronization rollback requires review: " + ", ".join(unresolved)) from None
        raise Error(f"Synchronization failed at {change.relative}. Applied files were restored.",
                    result={"failed": change.relative, "pending": [item.relative for item in changes]}) from exc


def markdown_changes(network: Network, *, create: bool, baseline=None,
                     fingerprints=None) -> tuple[list[Change], dict, list]:
    tags = dict(network.tags)
    changes, issues = [], list(network.issues)
    if any(item["severity"] == "error" for item in issues):
        return changes, tags, issues
    planning = roadmap.Roadmap(network.project)
    if planning.configured and planning.issues():
        issues.append(issue("invalid-roadmap", "Run blueprint roadmap validate", roadmap.source(network.project)))
        return changes, tags, issues
    views = planning.document_views()
    known = {entry["path"] for entry in network.documents.values()}
    if unknown := views.keys() - known:
        return changes, tags, [*issues, *(issue("roadmap-overview-unindexed",
            "The roadmap overview requires document metadata", path) for path in sorted(unknown))]
    for name in sorted(network.members.keys() - tags.keys()):
        relative = f"{network.doc_root}/tags/{name}.md"
        if not create:
            issues.append(issue("tag-page-missing", "Run blueprint tag sync to create this page", relative))
            continue
        try:
            page, text = new_tag(network, name)
            tags[name] = page
            changes.append(Change(relative, None, text))
            if fingerprints is not None:
                fingerprints[relative] = markdown_fingerprint(text, network.tag_section(page))
        except (Error, OSError, UnicodeError):
            issues.append(issue("tag-page-invalid", "Cannot create tag page", relative))
    for entry in [*network.documents.values(), *network.tags.values()]:
        path = entry["path"]
        sections = network.tag_section(entry) if entry["type"] == "tag" else network.sections(entry, tags)
        if entry["type"] != "tag":
            sections["roadmap"] = views.get(path)
        try:
            current = network.project.require(path).read_bytes()
            relative = path.removeprefix(network.doc_root + "/")
            stream = BytesIO(current)
            if read_front_matter(stream) != network.headers[relative]:
                raise Error("Metadata changed during synchronization planning")
            # Canonical user input is opaque, including any literal generated-marker examples.
            data = parse_yaml(network.headers[relative], "front matter")
            if data.get("prompt_role") == "original":
                continue
            if baseline is not None:
                fingerprint = markdown_fingerprint(current, sections)
                if baseline.get(path) == fingerprint:
                    fingerprints[path] = fingerprint
                    continue
            document = current
            payload = None
            if origin := data.get("legacy_source"):
                offset = stream.tell()
                size = legacy_payload_size(current[offset:], origin)
                payload = current[offset:offset + size]
                trailer = payload[len(payload.rstrip(b"\r\n")):]
                placeholder = b"\n<!-- Legacy payload -->" + trailer
                document = current[:offset] + placeholder + current[offset + size:]
            rendered, missing = doc_sections.render(document.decode("utf-8"), sections)
            updated = rendered.encode("utf-8")
            if payload is not None:
                updated = updated[:offset] + payload + updated[offset + len(placeholder):]
            if fingerprints is not None:
                fingerprints[path] = markdown_fingerprint(updated, sections)
            if updated != current:
                changes.append(Change(path, current, updated))
                if not create:
                    code = "generated-markers-missing" if missing else "generated-links-stale"
                    issues.append(issue(code, "Run blueprint doc sync-links to update generated Markdown", path))
        except (Error, OSError, UnicodeError) as exc:
            issues.append(issue("generated-markdown-invalid", str(exc) if isinstance(exc, Error) else
                                "Markdown could not be read", path))
    for name in sorted(tags.keys() - network.members.keys()):
        issues.append(issue("tag-unused", "No document uses this tag", tags[name]["path"], "info"))
    return changes, tags, issues


def markdown_fingerprint(contents: bytes, sections: dict) -> str:
    digest = hashlib.sha256(hashlib.sha256(contents).digest())
    digest.update(json_text(sections).encode("utf-8"))
    return digest.hexdigest()


def read_cache(project: Project) -> tuple[bytes | None, dict | None, bool]:
    """Treat missing or unrecognized local state as a cache miss."""
    try:
        path = project.path(CACHE_PATH)
        if path.exists() and not path.is_file():
            return None, None, False
        current = path.read_bytes()
        data = json.loads(current)
        if set(data) == {"schema_version", "fingerprints"} and isinstance(data["fingerprints"], dict):
            baseline = data["fingerprints"] if data["schema_version"] == CACHE_VERSION else None
            return current, baseline, True
    except FileNotFoundError:
        return None, None, True
    except (Error, TypeError, ValueError, OSError):
        pass
    return None, None, False


def artifacts(network: Network, tags: dict, report: dict) -> dict[str, bytes]:
    base = f"{network.project.logical('artifacts')}/documentation"
    return {f"{base}/index.json": json_text(network.index(tags)).encode("utf-8"),
            f"{base}/validation.json": json_text(report).encode("utf-8")}


def artifact_changes(network: Network, tags: dict, report: dict, *, require: bool) -> tuple[list[Change], list]:
    changes, issues = [], []
    expected_artifacts = artifacts(network, tags, report)
    for relative, expected in expected_artifacts.items():
        path = network.project.path(relative)
        try:
            if path.exists() and not path.is_file():
                raise Error(f"Documentation artifact is not a regular file: {relative}")
            current = path.read_bytes()
        except FileNotFoundError:
            current = None
        if current != expected:
            changes.append(Change(relative, current, expected))
    if require or len(changes) < len(expected_artifacts) or any(change.before is not None for change in changes):
        for change in changes:
            code = "documentation-index-missing" if change.before is None else "documentation-index-stale"
            issues.append(issue(code, "Run blueprint doc index to regenerate this artifact", change.relative))
    return changes, issues


def maintain(network: Network, operation: str, *, check_only=False, dry_run=False, changed=False) -> dict:
    syncing = operation == "sync"
    creating = syncing and not check_only
    cache_before, baseline, cache_writable = read_cache(network.project) if creating else (None, None, False)
    fingerprints = {} if cache_writable else None
    incremental = changed and baseline is not None
    markdown, tags, issues = markdown_changes(network, create=creating,
                                             baseline=baseline if incremental else None, fingerprints=fingerprints)
    validation = emit_report(NETWORK_CHECKS, issues)
    report = dict(validation)
    if syncing:
        mode = "incremental" if incremental else "full-fallback" if changed else "full"
        report.update(mode=mode, plan=dry_run,
                      documents_scanned=len(network.documents), files=[], files_written=0)
    if not report["ok"]:
        return report
    index, index_issues = artifact_changes(network, tags, validation, require=operation == "index" and check_only)
    if operation == "validate" or check_only:
        return {**report, **emit_report(NETWORK_CHECKS, [*issues, *index_issues])}
    changes = [*markdown, *index] if syncing else index
    for change in index:
        if change.before is None:
            continue
        try:
            current = json.loads(change.before)
            expected = json.loads(change.after)
            if not isinstance(current, dict) or expected.keys() != current.keys():
                raise ValueError
        except (UnicodeError, ValueError):
            issues.append(issue("documentation-artifact-unmanaged",
                                "Move this file aside before regenerating the documentation artifacts", change.relative))
    if any(item["severity"] == "error" for item in issues):
        return {**report, **emit_report(NETWORK_CHECKS, issues)}
    cache = []
    if fingerprints is not None:
        after = json_text({"schema_version": CACHE_VERSION,
                           "fingerprints": dict(sorted(fingerprints.items()))}).encode("utf-8")
        if cache_before != after:
            cache.append(Change(CACHE_PATH, cache_before, after))
    if not dry_run:
        apply(network.project, [*changes, *cache])
    document_paths = {document["path"] for document in network.documents.values()}
    tag_paths = {tag["path"] for tag in network.tags.values()}
    return {**report, "files": [change.relative for change in [*changes, *cache]],
            "files_written": len(changes) + len(cache) if not dry_run else 0,
            "documents_updated": sum(item.relative in document_paths for item in markdown),
            "tags_created": sum(item.before is None for item in markdown),
            "tag_indexes_updated": sum(item.relative in tag_paths for item in markdown)}


def execute(arguments, project: Project) -> dict:
    network = Network(project)
    operation = arguments.operation
    if operation in {"validate", "index", "sync", "sync-links"}:
        return maintain(network, "sync" if operation == "sync-links" else operation,
                        check_only=getattr(arguments, "check", False),
                        dry_run=getattr(arguments, "plan", False), changed=getattr(arguments, "changed", False))
    network.require_valid()
    if arguments.command == "tag":
        if operation in {"list", "unused"}:
            names = set(network.tags) - network.members.keys() if operation == "unused" else (
                network.tags.keys() | network.members.keys())
            entries = [network.tag_info(name) for name in sorted(names)[:arguments.limit]]
            for entry in entries:
                entry["document_count"] = len(entry.pop("documents"))
            return {"tags": entries, "total": len(names), "truncated": len(names) > len(entries)}
        name = tag_name(arguments.name)
        if operation == "create":
            if name in network.tags:
                return {"tag": network.tag_info(name), "plan": arguments.plan, "files": []}
            page, text = new_tag(network, name)
            if not arguments.plan:
                apply(project, [Change(page["path"], None, text)])
            return {"tag": network.tag_info(name, {name: page}), "plan": arguments.plan, "files": [page["path"]]}
        info = network.tag_info(name)
        result = network.selection(name=name, limit=arguments.limit, include_archived=arguments.include_archived)
        return {"tag": {key: value for key, value in info.items() if key != "documents"}, **result}
    if operation == "search":
        return network.search(arguments)
    if operation in {"graph", "context"}:
        return network.selection(document_id=getattr(arguments, "id", None), name=getattr(arguments, "tag", None),
                                 depth=arguments.depth, limit=arguments.limit, direction=arguments.direction,
                                 relations=arguments.relation, include_archived=arguments.include_archived)
    document = network.document(arguments.id)
    if operation == "show":
        contents = project.require(document["path"]).read_text(encoding="utf-8-sig")
        return {"document": document, "content": contents}
    if operation in {"relations", "backlinks"}:
        directions = ("incoming", "outgoing") if operation == "relations" else ("incoming",)
        return {"id": arguments.id, **{key: document[key][:arguments.limit] for key in directions},
                "totals": {key: len(document[key]) for key in directions}}
    return {"document": excerpt(document)}


def format_result(result: dict, arguments, fallback) -> str:
    if "content" in result:
        return result["content"].rstrip("\r\n")
    if "checks" in result:
        issues = result["issues"]
        details = getattr(arguments, "details", False)
        files = result.get("files", [])
        mode = f" ({result['mode']})" if "mode" in result else ""
        counts = " ".join(f"{key}: {sum(item['severity'] == key for item in issues)}"
                          for key in ("error", "warning", "info"))
        lines = [f"Documentation {'passed' if result['ok'] else 'needs attention'}{mode}. {counts}"]
        if "documents_scanned" in result:
            lines.append(f"Scanned {result['documents_scanned']} documents. Wrote {result['files_written']} files.")
        if "documents_updated" in result and files:
            lines.append(f"Document updates: {result['documents_updated']}. New tags: {result['tags_created']}. "
                         f"Tag index updates: {result['tag_indexes_updated']}.")
        visible = issues if details else [item for item in issues if item["severity"] != "info"][:5]
        lines.extend(f"{item['severity']}: {item.get('path', '')} {item['message']}".rstrip() for item in visible)
        if len(visible) < len(issues):
            lines.append("Use --json for all diagnostics.")
        if details or result.get("plan"):
            lines.extend(files if details else files[:10])
            if not details and len(files) > 10:
                lines.append(f"{len(files) - 10} more paths. Use --details to list them.")
        return "\n".join(lines)
    if "documents" in result:
        lines = [f"{result['tag']['title']}" if "tag" in result else "Documents"]
        for item in result["documents"]:
            reason = item["reason"]
            via = f" via {reason['via']} ({reason['type']})" if reason["kind"] == "relation" else ""
            lines.extend((f"{item['id']}  {item['title']}  [{item['status']}]  {item['path']}{via}",
                          "  " + " ".join(item["summary"].split())))
        if result["truncated"]:
            lines.append("More results available. Increase --limit.")
        return "\n".join(lines)
    if "tags" in result:
        lines = [f"{item['name']}  {item['document_count']}" for item in result["tags"]]
        if result["truncated"]:
            lines.append(f"{result['total']} tags in total. Increase --limit to see more.")
        return "\n".join(lines) or "No tags."
    return fallback(result)
