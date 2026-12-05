"""Markdown metadata, stable IDs and relations."""

from __future__ import annotations

import os
import re
import unicodedata
from datetime import date
from hashlib import sha256
from pathlib import Path
from typing import BinaryIO

from .core import Error, Project, check, emit_report, linked, parse_yaml, portable, yaml_text


TYPES = {
    "discussion": ("DISC", "discussions"),
    "decision": ("DEC", "decisions"),
    "design": ("DES", "design"),
    "architecture": ("ARC", "architecture"),
    "guide": ("GUIDE", "guides"),
    "reference": ("REF", "reference"),
    "review": ("REV", "reviews"),
}
TAG_NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
EXCLUDED = {"artifacts", "build", "dist", "node_modules", "__pycache__", "venv", "cache", "tmp", "temp"}
CHECKS = ["document-metadata", "document-id-uniqueness", "document-relations"]


def issue(code: str, message: str, path: str | None = None, severity: str = "error") -> dict:
    entry = {"severity": severity, "code": code, "message": message}
    if path:
        entry["path"] = path
    return entry


def front_matter(path: Path) -> str | None:
    with path.open("rb") as file:
        return read_front_matter(file)


def read_front_matter(file: BinaryIO) -> str | None:
    if file.readline().removeprefix(b"\xef\xbb\xbf").rstrip(b"\r\n") != b"---":
        return None
    header = []
    for line in file:
        if line.rstrip(b"\r\n") == b"---":
            return b"".join(header).decode("utf-8")
        header.append(line)
    raise Error("Unterminated YAML front matter")


def markdown_metadata(path: Path) -> dict | None:
    header = front_matter(path)
    return None if header is None else document_metadata(header)


def legacy_payload_size(body: bytes, origin: dict) -> int:
    size = origin["byte_length"] + 1
    content = body[:size]
    if len(content) != size or not content.startswith(b"\n") or sha256(content[1:]).hexdigest() != origin["sha256"]:
        raise Error("Legacy payload bytes differ from the recorded checksum")
    return size


def has_verbatim_payload(path: Path, relative: str) -> bool:
    parts = relative.split("/")
    legacy = "roadmap" in parts[:-1]
    prompt = "prompts" in parts[:-1]
    if not legacy and not prompt:
        return False
    try:
        with path.open("rb") as stream:
            header = read_front_matter(stream)
            data = document_metadata(header) if header is not None else {}
            if legacy and (origin := data.get("legacy_source")):
                legacy_payload_size(stream.read(origin["byte_length"] + 1), origin)
                return True
            if prompt and data.get("prompt_role") == "original":
                body = stream.read()
                return body.startswith(b"\n") and sha256(body[1:]).hexdigest() == data["source_sha256"]
    except (Error, OSError, UnicodeError):
        return False
    return False


def parse_markdown_metadata(text: str) -> dict | None:
    contents = text.splitlines()
    if not contents or contents[0] != "---":
        return None
    try:
        end = contents.index("---", 1)
    except ValueError:
        raise Error("Unterminated YAML front matter") from None
    return document_metadata("\n".join(contents[1:end]))


def document_metadata(header: str) -> dict:
    metadata = parse_yaml(header, "front matter")
    from . import lifecycle

    if isinstance(metadata, dict) and isinstance(metadata.get("type"), str) and metadata["type"] in lifecycle.STEMS:
        return lifecycle.metadata(metadata)
    check("document", metadata, "front matter")
    for name in metadata["tags"]:
        tag_name(name)
    expected = TYPES[metadata["type"]][0]
    if not metadata["id"].startswith(expected + "-"):
        raise Error("Document ID prefix differs from its type")
    if metadata["type"] == "review" and metadata["status"] in ("approved", "implemented") and (
        not metadata.get("evidence")
    ):
        raise Error("An approved or implemented review must cite evidence")
    if metadata.get("updated_on", "9999-12-31") < metadata.get("created_on", ""):
        raise Error("Document updated_on precedes created_on")
    return metadata


def tag_name(name: str) -> str:
    if len(name) > 80 or not TAG_NAME.fullmatch(name):
        raise Error("Expected a lowercase kebab-case tag of at most 80 characters")
    portable(name + ".md")
    return name


def markdown_paths(root: Path, issues: list):
    """Walk the documentation scope without following links or scanning tool output."""
    casing = {}

    def onerror(_):
        issues.append(issue("document-invalid", "A documentation directory could not be read"))

    for directory, folders, files in os.walk(root, onerror=onerror):
        directory = Path(directory)
        folders[:] = sorted(name for name in folders if not name.startswith(".") and name.casefold() not in EXCLUDED)
        candidates = [*folders, *sorted(name for name in files if not name.startswith(".") and (
            name.lower().endswith(".md") or (directory == root and name.casefold() == "tags")
        ))]
        for name in candidates:
            path = directory / name
            relative = path.relative_to(root).as_posix()
            try:
                portable(relative)
                key = unicodedata.normalize("NFC", relative).casefold()
                previous = casing.setdefault(key, relative)
                if previous != relative:
                    raise Error(f"Portable path collides with {previous}")
                if linked(path) or (name not in folders and not path.is_file()):
                    raise Error("Documentation path is a symbolic link, junction or special file")
                if directory == root and name.casefold() == "tags" and (name != "tags" or name not in folders):
                    raise Error("Tag pages require the directory tags/")
                if name not in folders:
                    yield path, relative
            except (Error, OSError) as exc:
                if name in folders:
                    folders.remove(name)
                issues.append(issue("document-path", str(exc) if isinstance(exc, Error) else "Cannot inspect path", relative))


def scan(root: Path, project_id: str | None, *, tag_paths: list | None = None, headers: dict | None = None,
         external_targets: dict | None = None, strict_external=False) -> tuple[dict, list]:
    indexed, issues, ambiguous = {}, [], set()
    if linked(root) or not root.is_dir():
        return indexed, [issue("missing-docs", "Documentation directory is missing")]
    for path, relative in markdown_paths(root, issues):
        if relative.startswith("tags/"):
            if tag_paths is not None:
                tag_paths.append((path, relative))
            continue
        try:
            header = front_matter(path)
            if header is None:
                if any(folder == path.relative_to(root).parts[0] for _, folder in TYPES.values()):
                    issues.append(issue("missing-front-matter", "This document directory requires metadata", relative))
                continue
            metadata = document_metadata(header)
            if headers is not None:
                headers[relative] = header
            document_id = metadata["id"]
            if document_id in indexed:
                ambiguous.add(document_id)
                issues.append(issue("duplicate-id", f"Duplicate document ID {document_id}", relative))
            else:
                indexed[document_id] = (relative, metadata)
        except (Error, OSError, UnicodeError) as exc:
            message = str(exc) if isinstance(exc, Error) else "Document could not be read"
            issues.append(issue("document-invalid", message, relative))
    for document_id, (relative, metadata) in indexed.items():
        for relation in metadata["relations"]:
            target = relation["target"]
            destination = relation.get("project", project_id)
            if destination != project_id:
                if target not in (external_targets or {}).get(destination, {}):
                    issues.append(issue("external-relation", f"External document {destination}/{target} cannot be verified",
                                        relative, "error" if strict_external else "warning"))
            elif target == document_id:
                issues.append(issue("self-relation", f"Document {target} references itself", relative))
            elif target not in indexed:
                issues.append(issue("missing-relation", f"Local document {target} does not exist", relative))
            elif target in ambiguous:
                issues.append(issue("ambiguous-relation", f"Local document {target} has duplicate IDs", relative))
    return indexed, issues


def validate_docs(root: Path, project_id: str | None = None) -> dict:
    _, issues = scan(root, project_id)
    return emit_report(CHECKS, issues)


def new(project: Project, kind: str, title: str, summary: str, *, plan: bool) -> dict:
    indexed, issues = scan(project.path(project.logical("documentation")), project.data["project"]["id"])
    if any(item["code"] in ("duplicate-id", "document-invalid") for item in issues):
        raise Error("Fix invalid or duplicate document IDs before allocating a new one")
    prefix, folder = TYPES[kind]
    greatest = max((int(key.split("-")[1]) for key in indexed if key.startswith(prefix + "-")), default=0)
    document_id = f"{prefix}-{greatest + 1:03d}"
    from .prompt_records import slug

    relative = f"{project.logical('documentation')}/{folder}/{document_id}-{slug(title, fallback=kind)}.md"
    path = project.path(relative)
    if path.exists():
        raise Error(f"Document already exists: {relative}")
    metadata = {
        "schema_version": 1, "id": document_id, "type": kind, "title": title, "status": "draft",
        "summary": summary, "tags": [], "relations": [], "created_on": date.today().isoformat(),
    }
    check("document", metadata)
    template = project.require(f".blueprint/templates/{kind}.md").read_text(encoding="utf-8")
    text = f"---\n{yaml_text(metadata)}---\n\n" + template.replace("{{title}}", title)
    if not plan:
        # O_EXCL prevents replacing a file created outside the project lock.
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8", newline="\n") as file:
            file.write(text)
    return {"plan": plan, "file": relative, "id": document_id}
