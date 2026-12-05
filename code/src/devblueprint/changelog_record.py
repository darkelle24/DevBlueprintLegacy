"""Record semantic changelog entries without asking clients for Git metadata."""

import json
import re
import sys
from contextlib import nullcontext
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator

from . import changelog, changelog_merge, changelog_references, git_standard as git, release_ledger as ledger, release_manager
from .core import Error, bundled, read_json


CATEGORIES = {"feat": "Fonctionnalités", "fix": "Corrections", "docs": "Documentation", "test": "Tests",
              "perf": "Performances", "refactor": "Refactorisation", "ci": "Intégration continue",
              "build": "Construction", "chore": "Configuration", "revert": "Annulations",
              "style": "Style", "merge": "Intégration"}
MAX_INPUT = 256 * 1024
BLOCK_START = re.compile(r"^(?:#{1,6}\s|[-*+]\s|\d+[.)]\s|`{3,}|~{3,}|>|[-*_]{3,}\s*$)")


def issue(code, field):
    return {"code": code, "field": field}


def fail(*issues):
    return {"ok": False, "issues": list(issues)}


def read_input(path):
    def unique_keys(pairs):
        data = dict(pairs)
        if len(pairs) != len(data):
            raise ValueError("Duplicate JSON key")
        return data

    if path == "-":
        text = sys.stdin.read(MAX_INPUT + 1)
    else:
        with Path(path).open(encoding="utf-8-sig") as stream:
            text = stream.read(MAX_INPUT + 1)
    if len(text) > MAX_INPUT:
        raise ValueError("JSON input is too large")
    return json.loads(text, object_pairs_hook=unique_keys)


def field_name(path):
    return "".join(f"[{part}]" if isinstance(part, int) else f".{part}" for part in path).lstrip(".") or "input"


def schema_issues(schema, payload):
    findings = {}
    for error in schema.iter_errors(payload):
        path = tuple(error.absolute_path)
        if error.validator == "required":
            fields = [(*path, name) for name in error.validator_value if name not in error.instance]
        elif error.validator == "additionalProperties":
            fields = [(*path, name) for name in error.instance if name not in error.schema["properties"]]
        else:
            fields = [path]
        for field in fields:
            code, name = f"schema-{error.validator}", field_name(field)
            findings[(code, name)] = issue(code, name)
    return list(findings.values())


def semantic_issues(payload):
    text = {"summary": payload["summary"]}
    text.update({f"changes[{i}].description": row["description"] for i, row in enumerate(payload["changes"])})
    for key in ("compatibility", "version_summary"):
        text.update({f"{key}[{i}]": line for i, line in enumerate(payload.get(key, []))})
    return [issue("expected-semantic-line", field) for field, value in text.items()
            if len(value.splitlines()) != 1 or any(ord(char) < 32 for char in value)
            or "<!--" in value or "-->" in value or (field == "summary" and BLOCK_START.match(value))]


def format_entry(project, rules, item, details, payload, current_view, *, legacy_references=False):
    parsed = git.SUBJECT.fullmatch(item.message.splitlines()[0]) if item.message else None
    if not parsed or not git.committed_message(project.root, rules, item)["ok"]:
        return None, [issue("invalid-commit-subject", "commit")]
    emoji, kind, scope, bang = parsed.groups()[:4]
    scope = scope or next(iter(rules.data["scopes"]), "core")
    primary = f"{emoji} {kind}({scope})" + ("!" if bang else "")
    issues, categories = [], {}
    breaking = details["breaking"] or any(change.get("breaking") for change in payload["changes"])
    warn = payload.get("compatibility", [])
    if breaking and not warn:
        issues.append(issue("missing-breaking-description", "compatibility"))
    version_summary = payload.get("version_summary")
    if details["version_changed"] != bool(version_summary):
        issues.append(issue("missing-version-summary" if details["version_changed"] else "unexpected-version-summary", "version_summary"))
    for i, change in enumerate(payload["changes"]):
        kind = change["type"]
        allowed = rules.data["types"].get(kind)
        if not allowed:
            issues.append(issue("commit-type-not-allowed", f"changes[{i}].type"))
            continue
        scopes = ", ".join(change.get("scopes", [])) or scope
        line_break = change.get("breaking", False)
        glyph = rules.emoji("boom" if line_break else allowed[0])
        _, problems = git.qualification(rules, glyph, kind, scopes, line_break, editorial=True)
        if problems:
            issues.extend(issue(code, f"changes[{i}].scopes") for code in problems)
            continue
        category = "Ruptures de compatibilité" if line_break else CATEGORIES.get(kind, kind)
        line = f"{glyph} {kind}({scopes}){'!' if line_break else ''}: {change['description'].strip()}"
        categories.setdefault(f"{glyph} {category}", {}).setdefault(line, None)
    resolver = changelog_references.Resolver(project, rules.data["changelog"]["path"], current_view)
    links = {}
    for key in ("references", "migrations"):
        for i, path in enumerate(payload.get(key, [])):
            try:
                link = resolver.from_path(path)
            except (ValueError, Error):
                issues.append(issue("invalid-reference", f"{key}[{i}]"))
                continue
            links.setdefault(link.reference.destination, link)
    if issues:
        return None, issues
    lines = [f"### {item.message.splitlines()[0]}"]
    if details["version_changed"]:
        lines = ["---", "", f"## 🔖 VERSION {details['version']}", "",
                 f"**Changement de version : {details['previous_version'] or '—'} → {details['version']}**"]
    lines += ["", f"Date : {item.date}", f"Commit : {changelog_merge.reference(project.root, item.sha)}",
              "", "#### Résumé", "", payload["summary"].strip()]
    if version_summary:
        lines += ["", "### Résumé de la version", "", *[f"- {primary}: {line.strip()}" for line in version_summary]]
    for category, rows in categories.items():
        lines += ["", f"#### {category}", "", *[f"- {line}" for line in rows]]
    if rules.data["changelog"]["entry_format"] == "legacy":
        lines += ["", "**Changements**", "", "Détails dans les catégories ci-dessus.",
                  "", "**Impact**", "", payload["summary"].strip()]
    if warn:
        lines += ["", "#### Compatibilité et migration", ""]
        if breaking:
            lines += ["**BREAKING CHANGE**", ""]
        lines += [f"> {line.strip()}" for line in warn]
    if links:
        rows = [f"- [Référence {i}](<{href}>)" for i, href in enumerate(links, 1)] if legacy_references else (
            changelog_references.render(links.values())
        )
        lines += ["", f"#### {changelog.REFERENCE_SECTION}", "", *rows]
    entry = {"markdown": "\n".join(lines) + "\n"}
    for key in ("references", "migrations"):
        if payload.get(key):
            entry[key] = list(dict.fromkeys(payload[key]))
    if breaking:
        entry["compatibility"] = "breaking"
    return entry, []


def record(project, rules, *, input_path, commit_ref, preview, details, relocate_links=True):
    try:
        payload = read_input(input_path)
    except (OSError, ValueError, UnicodeError, RecursionError):
        return fail(issue("invalid-json-input", "input"))
    schema = Draft202012Validator(read_json(bundled(".blueprint/schemas/changelog-record.schema.json")))
    if issues := schema_issues(schema, payload):
        return fail(*issues)
    if issues := semantic_issues(payload):
        return fail(*issues)
    root = project.root
    with project.project_lock() if not preview else nullcontext():
        with git.worktree_index_lock(root) if not preview else nullcontext():
            shas = release_manager.sequence(project, rules, worktree=True)
            try:
                sha = git.revision(root, commit_ref or "HEAD")
            except Error:
                return fail(issue("commit-unavailable", "commit"))
            if sha not in shas:
                return fail(issue("commit-outside-first-parent", "commit"))
            item = git.commit(root, sha)
            from .git_sessions import technical

            if technical(item) is not None:
                return fail(issue("technical-commit-does-not-receive-an-entry", "commit"))
            if len(item.parents) > 1:
                return fail(issue("use-merge-consolidation", "commit"))
            before = release_manager.require_ledger(project)
            if not before.get("timeline"):
                return fail(issue("adopt-timeline-first", "ledger"))
            index = ledger.positions(shas)
            read_version = lru_cache(maxsize=None)(lambda oid: changelog.version(root, rules, oid))
            current_view = ledger.render_history(project, rules, before, index, read_version=read_version)
            metadata = changelog.details(project, rules, item, read_version=read_version)
            entry, issues = format_entry(project, rules, item, metadata, payload, current_view)
            if issues:
                return fail(*issues)
            existing = before["entries"].get(sha)
            if existing is not None and existing != entry:
                legacy, _ = format_entry(project, rules, item, metadata, payload, current_view, legacy_references=True)
                path = rules.data["changelog"]["path"]
                resolver = changelog_references.Resolver(project, path, current_view)
                normalized = existing | {"markdown": changelog_references.refresh_labels(existing["markdown"], resolver)}
                if existing != legacy and normalized != entry:
                    return fail(issue("entry-already-exists", "commit"))
                entry = existing
            after = before | {"entries": before["entries"] | {sha: entry}}
            ledger.validate(after)
            rendered = ledger.render_history(project, rules, after, index, read_version=read_version)
            valid_ref = changelog.reference_checker(project, rules.data["changelog"]["path"], rendered, None)
            failures = changelog.validate_entry(entry["markdown"].splitlines(), metadata, rules,
                                                resolve_prefix=lambda prefix, oid: git.output(
                                                    root, "rev-parse", f"--disambiguate={prefix}").splitlines() == [oid])
            failures += changelog.reference_issues(entry["markdown"].splitlines(), valid_ref)
            for spec in git.version_sources(rules.data):
                for oid in dict.fromkeys((sha, shas[-1])):
                    value, state = changelog.version(root, rules, oid, spec=spec)
                    if state != "known" or (value, state) != read_version(oid):
                        failures.append("product-version-source-mismatch")
            if failures:
                return fail(*(issue(code, "entry") for code in dict.fromkeys(failures)))
            if preview:
                return {"ok": True, "commit": sha, "dry_run": True, "markdown": entry["markdown"]}
            if git.revision(root, "HEAD") != shas[-1]:
                return fail(issue("branch-changed-retry", "commit"))
            changed = release_manager.write_views(project, rules, before, after, rendered,
                                                  positions=index, read_version=read_version,
                                                  relocate_links=relocate_links)
            return {"ok": True, "commit": sha} | ({"changed": changed} if details else {})
