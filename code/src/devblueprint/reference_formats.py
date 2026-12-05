"""Conservative adapters for literal path fields outside Markdown."""

import ast
import json
import re
import tomllib
from dataclasses import dataclass
from pathlib import PurePosixPath

import yaml

from .core import Error, portable

STRUCTURED = {".yaml", ".yml", ".json", ".toml"}
PROVENANCE = {"archive", "archives", "examples", "legacy_source", "moved_from", "provenance", "reference_redirects"}
FRONT_MATTER_PATH_LISTS = {"documents", "evidence", "references"}
TOML_PATH = re.compile(r'''(?m)^[ \t]*(path|file|overview)[ \t]*=[ \t]*(?P<value>"[^"\r\n\\]+"|'[^'\r\n]+')[ \t]*(?=#|\r?$)''')


@dataclass(frozen=True)
class PathField:
    start: int
    end: int
    value: str
    quote: str = ""
    report_only: bool = False
    dot: bool = False

    def replacement(self, path):
        path = ("./" if self.dot else "") + path
        if self.quote == '"':
            return json.dumps(path, ensure_ascii=False)
        if self.quote == "'":
            return "'" + path.replace("'", "''") + "'"
        if all(char.isalnum() or char in "/-._" for char in path):
            return path
        return json.dumps(path, ensure_ascii=False)


def root_path(value):
    try:
        return portable(value.removeprefix("./"))
    except Error:
        return None


def structured(text, name, affected, *, front_matter=False):
    root_file = PurePosixPath(name).parent == PurePosixPath(".")
    workflow = name.startswith(".github/workflows/")
    is_json = name.endswith(".json")
    try:
        if is_json:
            json.loads(text)
        tree = yaml.compose(text, Loader=yaml.SafeLoader)
    except (ValueError, yaml.YAMLError, RecursionError):
        return
    stack = [tree]
    seen = set()
    while stack:
        node = stack.pop()
        if id(node) in seen:
            continue
        seen.add(id(node))
        if isinstance(node, yaml.SequenceNode):
            stack.extend(node.value)
        elif isinstance(node, yaml.MappingNode):
            for key, value in node.value:
                if not isinstance(key, yaml.ScalarNode) or key.value in PROVENANCE:
                    continue
                if not isinstance(value, yaml.ScalarNode):
                    if front_matter and key.value in FRONT_MATTER_PATH_LISTS and isinstance(value, yaml.SequenceNode):
                        for item in value.value:
                            if field := path_field(item, text, affected):
                                yield field
                    else:
                        stack.append(value)
                    continue
                if (root_file and key.value in {"path", "file"}) or (
                    workflow and (key.value == "working-directory" or (key.value == "uses" and value.value.startswith("./")))
                ) or (front_matter and key.value == "overview"):
                    if field := path_field(value, text, affected):
                        yield field


def path_field(node, text, affected):
    if not isinstance(node, yaml.ScalarNode) or node.tag != "tag:yaml.org,2002:str" or node.style not in (None, '"', "'"):
        return None
    path = root_path(node.value)
    if path not in affected:
        return None
    start, end = node.start_mark.index, node.end_mark.index
    quote = node.style or ""
    if text[start:end] == quote + node.value + quote:
        return PathField(start, end, path, quote, dot=node.value.startswith("./"))
    return None


def python_paths(text, affected):
    """Report path literals in I/O calls; their runtime CWD cannot be inferred."""
    try:
        tree = ast.parse(text)
    except (ValueError, SyntaxError, RecursionError):
        return
    lines = text.splitlines(keepends=True)
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line))
    for call in ast.walk(tree):
        if not isinstance(call, ast.Call) or not call.args:
            continue
        function = call.func
        if not (isinstance(function, ast.Name) and function.id in {"open", "Path"}
                or isinstance(function, ast.Attribute) and function.attr in {"open", "Path"}):
            continue
        arg = call.args[0]
        if not isinstance(arg, ast.Constant) or not isinstance(arg.value, str):
            continue
        path = root_path(arg.value)
        if path in affected:
            column = len(lines[arg.lineno - 1].encode("utf-8")[:arg.col_offset].decode("utf-8"))
            start = offsets[arg.lineno - 1] + column
            yield PathField(start, start, path, report_only=True)


def references(text, name, affected):
    suffix = PurePosixPath(name).suffix.casefold()
    if suffix == ".toml":
        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError:
            return
        # A match is accepted only for a root field that the parser identified.
        root = re.split(r"(?m)^[ \t]*\[", text, maxsplit=1)[0]
        for match in TOML_PATH.finditer(root):
            raw = match["value"]
            path = root_path(raw[1:-1])
            if data.get(match[1]) != raw[1:-1] or path not in affected:
                continue
            try:
                tomllib.loads(text[:match.end()])
            except tomllib.TOMLDecodeError:
                continue
            yield PathField(*match.span("value"), path, raw[0], dot=raw[1:-1].startswith("./"))
    elif suffix in STRUCTURED:
        yield from structured(text, name, affected)
    elif suffix == ".py":
        yield from python_paths(text, affected)
    elif suffix in {".md", ".markdown"} and (header := re.match(r"^(---\r?\n.*?)^---\r?$", text, re.M | re.S)):
        yield from structured(header[1], name, affected, front_matter=True)
