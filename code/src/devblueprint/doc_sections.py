"""Render and verify the Markdown regions owned by the documentation network."""

import hashlib
import posixpath
import re
import textwrap
from pathlib import PurePosixPath
from urllib.parse import quote

from .core import Error


MARKER = re.compile(r"<!-- blueprint:(tags|relations|backlinks|tag-index|roadmap):(start|end) -->")
MARKER_LIKE = re.compile(r"^ {0,3}<!--\s*blueprint:(?:tags|relations|backlinks|tag-index|roadmap)\b")
FENCE = re.compile(r"^ {0,3}(\x60{3,}|~{3,})(.*)$")
RAW_CODE = re.compile(r"^ {0,3}<(pre|script|style|textarea)(?=[\s>])", re.IGNORECASE)
SEAL = re.compile(r"<!-- blueprint:generated sha256=([0-9a-f]{64}) -->\n")
ESCAPE_TEXT = str.maketrans({char: f"&#{ord(char)};" for char in "\\[]&<>|*_~!" + chr(96)})


def text_label(value: str) -> str:
    return " ".join(value.split()).translate(ESCAPE_TEXT)


def reference_label(destination: str, candidates=()) -> str:
    path = PurePosixPath(destination)
    alternatives = [PurePosixPath(other) for other in candidates if other != destination]
    if not alternatives:
        return path.stem
    parents = path.parts[:-1]
    for depth in range(1, len(parents) + 1):
        if all(other.parts[:-1][-depth:] != parents[-depth:] for other in alternatives):
            return f"{path.stem} — {'/'.join(parents[-depth:])}"
    if all(other.parent != path.parent for other in alternatives):
        return f"{path.stem} — {path.parent}"
    return path.name


def link(source: str, destination: str, label: str | None = None) -> str:
    relative = posixpath.relpath(destination, posixpath.dirname(source) or ".")
    return f"[{text_label(reference_label(destination) if label is None else label)}]({quote(relative, safe='/')})"


def summary_lines(summary: str) -> list[str]:
    return textwrap.wrap(text_label(summary), initial_indent="  ", subsequent_indent="  ",
                         width=80, break_long_words=False, break_on_hyphens=False)


def digest(body: str) -> str:
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def body_for(content: str) -> str:
    payload = f"\n{content}\n\n" if content else "\n"
    return f"<!-- blueprint:generated sha256={digest(payload)} -->\n{payload}"


def marker_positions(text: str, allowed: dict) -> tuple[dict, bool]:
    positions = {}
    active = None
    fence = None
    raw_code = None
    open_comment = False
    offset = 0
    header = text.removeprefix("\ufeff").startswith(("---\n", "---\r\n"))
    for index, line in enumerate(text.splitlines(keepends=True)):
        start, offset = offset, offset + len(line)
        value = line.rstrip("\r\n")
        if header:
            if index and value == "---":
                header = False
            continue
        if open_comment:
            open_comment = "-->" not in value
            continue
        if raw_code:
            if raw_code in value.casefold():
                raw_code = None
            continue
        delimiter = FENCE.fullmatch(value)
        if fence:
            if delimiter and delimiter[1][0] == fence[0] and len(delimiter[1]) >= len(fence) and not delimiter[2].strip():
                fence = None
            continue
        if delimiter and (delimiter[1][0] == "~" or chr(96) not in delimiter[2]):
            fence = delimiter[1]
            continue
        raw = RAW_CODE.match(value)
        if raw:
            closer = f"</{raw[1].casefold()}>"
            if closer not in value.casefold():
                raw_code = closer
            continue
        marker = MARKER.fullmatch(value)
        if not marker:
            if MARKER_LIKE.match(value):
                raise Error("Malformed generated marker")
            if active is None and value.startswith("<!-- blueprint:generated"):
                raise Error("Generated checksum is outside its marker pair")
            comment = value.find("<!--")
            if comment != -1 and "-->" not in value[comment:]:
                open_comment = True
            continue
        kind, boundary = marker.groups()
        if kind not in allowed:
            raise Error(f"Unexpected {kind} markers in this document")
        if boundary == "start" and active is None and kind not in positions:
            active = (kind, offset)
        elif boundary == "end" and active and active[0] == kind:
            positions[kind] = (active[1], start)
            active = None
        else:
            raise Error(f"Duplicated, nested or misplaced {kind} marker")
    if active:
        raise Error(f"Missing closing {active[0]} marker")
    return positions, fence is not None or raw_code is not None or open_comment


def render(text: str, sections: dict[str, str | None]) -> tuple[str, list[str]]:
    """Preserve text outside existing pairs. Append a pair for each new section."""
    positions, open_fence = marker_positions(text, sections)
    edits, missing, append = [], [], []
    newline = "\r\n" if text.partition("\n")[0].endswith("\r") else "\n"
    for kind, content in sections.items():
        if kind not in positions:
            if content is not None:
                missing.append(kind)
                append.append(f"<!-- blueprint:{kind}:start -->\n{body_for(content)}<!-- blueprint:{kind}:end -->\n")
            continue
        start, end = positions[kind]
        old = text[start:end].replace("\r\n", "\n")
        seal = SEAL.match(old)
        expected = body_for(content or "")
        if seal:
            if digest(old[seal.end():]) != seal[1]:
                raise Error(f"Unexpected edits inside the {kind} section")
        elif old.strip():
            raise Error(f"Nonempty {kind} section has no generated checksum")
        marker_newline = "\r\n" if text[max(0, start - 2):start] == "\r\n" else "\n"
        edits.append((start, end, expected.replace("\n", marker_newline)))
    for start, end, value in sorted(edits, reverse=True):
        text = text[:start] + value + text[end:]
    if append:
        if open_fence:
            raise Error("Cannot append generated sections inside an unclosed Markdown code fence or comment")
        separator = "" if not text or text.endswith(newline * 2) else newline if text.endswith(newline) else newline * 2
        text += separator + "\n".join(append).replace("\n", newline)
    return text, missing
