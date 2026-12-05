"""Project Git policy, commit validation and explicit repository hooks."""

from __future__ import annotations

import os
import re
import subprocess
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from .core import Error, Project, bundled, check, git, linked, portable, read_json, read_yaml, scoped


SHA = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
SCOPE = r"[a-z0-9]+(?:[./_-][a-z0-9]+)*"
QUALIFIER = rf"([^ \t,]+) ([a-z][a-z0-9-]*)(?:\(({SCOPE}(?:, ?{SCOPE})*)\))?(!)?"
SUBJECT = re.compile(rf"{QUALIFIER}: (\S(?:.*\S)?)\Z")
TRAILER = re.compile(r"(?:BREAKING CHANGE|BREAKING-CHANGE|[A-Za-z][A-Za-z0-9-]*):[ \t]+\S")
NATIVE_MERGE = re.compile(r"Merge (?:pull request #[1-9][0-9]* from \S+|(?:remote-tracking )?(?:branch(?:es)?|tags?|commits?) .+)")
HOOK = b'#!/bin/sh\n# DevBlueprint commit-msg v1\nexec blueprint git validate --hook --message-file "$1"\n'
PRE_PUSH_HOOK = (
    b"#!/bin/sh\n# DevBlueprint pre-push v1\n"
    b"while read -r local_ref local_sha remote_ref remote_sha; do\n"
    b'    case "$local_ref" in\n'
    b'        refs/heads/*) blueprint git before-push --head "$local_sha" || exit $? ;;\n'
    b"    esac\n"
    b"done\n"
)


def query(root: Path, *args: str, binary: bool = False, stdin: str | None = None) -> subprocess.CompletedProcess:
    env = {key: value for key, value in os.environ.items()
           if key.upper() not in {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_NAMESPACE"}}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_NO_REPLACE_OBJECTS="1")
    encoding = {} if binary else {"encoding": "utf-8", "errors": "replace"}
    return subprocess.run(["git", "-C", str(root), *args], input=stdin, **encoding,
                          capture_output=True, timeout=60, check=False, env=env)


def output(root: Path, *args: str) -> str:
    result = query(root, *args)
    if result.returncode:
        raise Error(f"Git {args[0]} failed. Check the repository and requested history bounds.")
    return result.stdout


def repo(project: Project) -> Path:
    top = Path(git(project.root, "rev-parse", "--show-toplevel")).resolve()
    if top != project.root:
        raise Error("The DevBlueprint project must be the root of its Git worktree")
    return top


def revision(root: Path, value: str, *, empty: bool = False) -> str | None:
    resolved = query(root, "rev-parse", "--verify", "--end-of-options", f"{value}^{{commit}}")
    if not resolved.returncode and SHA.fullmatch(resolved.stdout.strip()):
        return resolved.stdout.strip()
    if empty and value == "HEAD" and not query(root, "symbolic-ref", "-q", "HEAD").returncode:
        return None
    raise Error("The Git history boundary is unavailable locally. Fetch the full history or select an existing commit.")


def require_full_history(root: Path) -> None:
    if output(root, "rev-parse", "--is-shallow-repository").strip() != "false":
        raise Error("Shallow clone. Fetch full history (git fetch --unshallow) and retry.")


@contextmanager
def worktree_index_lock(root: Path):
    index = Path(output(root, "rev-parse", "--path-format=absolute", "--git-path", "index").strip())
    lock = index.with_name(index.name + ".lock")
    try:
        handle = lock.open("xb")
    except FileExistsError:
        raise Error("Git has locked the index; finish the other operation before recording changelog data") from None
    try:
        yield
    finally:
        handle.close()
        lock.unlink(missing_ok=True)


def normalize_emoji(emoji: str) -> str:
    return emoji.removesuffix("\ufe0f")


@dataclass
class Policy:
    data: dict
    glyphs: dict[str, str]

    def emoji(self, name: str) -> str:
        return self.glyphs[name]


def policy(project: Project) -> Policy:
    # Older installed blueprints can use the package defaults before adoption.
    installed = project.path(".blueprint/git").exists()
    source = project.require if installed else bundled
    bundled_defaults = read_yaml(bundled(".blueprint/git/defaults.yml"))
    defaults = read_yaml(source(".blueprint/git/defaults.yml")) if installed else bundled_defaults
    check("git", defaults)
    path = project.path(f"{project.logical('configuration')}/git.yml")
    override = read_yaml(path) if path.is_file() else {"schema_version": 1}
    check("git", override, "git.yml")
    effective = defaults | override
    for section in ("changelog", "release"):
        # An installed base from before these options can still provide overrides.
        effective[section] = bundled_defaults[section] | defaults[section] | override.get(section, {})
    effective["main_branch"] = effective["main_branch"].strip()
    if query(project.root, "check-ref-format", f"refs/heads/{effective['main_branch']}").returncode:
        raise Error("Git policy contains an invalid main branch")
    for path in (effective["changelog"]["path"], effective["release"]["roadmap"],
                 effective["release"].get("openspec_changes")):
        if path is not None:
            portable(path)
    ledger_path = f"{project.logical('configuration')}/releases.yml"
    if effective["changelog"]["path"].casefold() == ledger_path.casefold():
        raise Error("The changelog and release ledger must use distinct paths")
    reserved = {effective["changelog"]["path"], ledger_path}
    for spec in version_sources(effective):
        path = portable(spec["path"])
        if path in reserved or path.startswith(".blueprint/"):
            raise Error("Product version sources must be distinct from one another, the changelog and the installed base")
        reserved.add(path)
        if spec["format"] in {"json", "toml"} and not spec.get("key"):
            raise Error("JSON and TOML version sources require a dotted key")
        if spec["format"] == "csproj" and spec.get("key") and not re.fullmatch(r"[A-Za-z_][\w.-]*", spec["key"]):
            raise Error("Invalid csproj version element")
        if spec["format"] == "pattern":
            try:
                pattern = re.compile(spec.get("key", ""), re.MULTILINE)
            except re.error:
                raise Error("Invalid version source pattern") from None
            if pattern.groups != 1:
                raise Error("Version source pattern must have exactly one capture group")
    catalog = read_json(source(".blueprint/git/gitmojis.json"))
    glyphs = catalog["gitmojis"] | catalog["devblueprint_extensions"]
    custom = effective.get("custom_gitmojis", {})
    if glyphs.keys() & custom.keys() or any(
        not re.fullmatch(r"[\u2190-\u27ff\U0001f000-\U0001faff][\u200d\ufe0f\u2190-\u27ff\U0001f000-\U0001faff]*", glyph)
        for glyph in custom.values()
    ):
        raise Error("Custom Gitmojis require distinct names and Unicode emoji glyphs")
    glyphs |= custom
    if len({normalize_emoji(glyph) for glyph in glyphs.values()}) != len(glyphs):
        raise Error("Gitmoji catalog has duplicate Unicode glyphs")
    if any(name not in glyphs for names in effective["types"].values() for name in names):
        raise Error("Git policy contains a name absent from the Gitmoji catalog and DevBlueprint extensions")
    return Policy(effective, glyphs)


def version_sources(settings: dict) -> list[dict]:
    primary = settings["version"]
    return [] if primary["format"] == "none" else [primary, *primary.get("secondary", ())]


@dataclass(frozen=True)
class Commit:
    sha: str
    parents: tuple[str, ...]
    date: str
    email: str
    message: str


def commit(root: Path, sha: str) -> Commit:
    shown = output(root, "show", "-s", "--format=%H%x00%P%x00%cI%x00%ae%x00%B", sha)
    actual, parents, date, email, message = shown.split("\0", 4)
    return Commit(actual, tuple(parents.split()), date.split("T", 1)[0], email, message.rstrip())


def changed(root: Path, item: Commit) -> set[str]:
    args = [item.parents[0], item.sha] if item.parents else ["--root", item.sha]
    names = output(root, "diff-tree", "-r", "--name-only", "--no-renames", "--no-commit-id", "-z", *args)
    return set(names.rstrip("\0").split("\0")) if names else set()


def qualification(rules: Policy, emoji: str, kind: str, scope: str | None, breaking: bool, *,
                  editorial: bool = False) -> tuple[str | None, list[str]]:
    settings = rules.data
    emoji_name = next((name for name, glyph in rules.glyphs.items()
                       if normalize_emoji(glyph) == normalize_emoji(emoji)), None)
    issues = []
    if kind not in settings["types"]:
        issues.append("commit-type-not-allowed")
    if emoji_name is None:
        issues.append("unknown-unicode-gitmoji")
    elif emoji_name not in settings["types"].get(kind, ()) and not (
        emoji_name == "boom" and (breaking or editorial) and kind in settings["types"]
    ):
        issues.append("gitmoji-type-mismatch")
    if emoji_name == "boom" and not (breaking or editorial):
        issues.append("breaking-gitmoji-requires-breaking-marker")
    scopes = [part.strip() for part in scope.split(",")] if scope else []
    if ((editorial or settings["scope_required"]) and not scopes
            or len(scopes) != len(set(scopes))
            or (not editorial and len(scopes) > 1 and not settings.get("multiple_scopes", False))
            or (settings["scopes"] and any(part not in settings["scopes"] for part in scopes))):
        issues.append("scope-not-allowed-or-missing")
    return emoji_name, issues


def message_trailers(message: str) -> list[str]:
    # A trailer block follows a blank line. Allow indented continuation lines.
    message = message.replace("\r\n", "\n").rstrip()
    footer = message.rpartition("\n\n")[2].splitlines() if "\n\n" in message else []
    if footer and TRAILER.match(footer[0]) and all(
        TRAILER.match(line) or line.startswith((" ", "\t")) for line in footer
    ):
        return footer
    return []


def message_result(rules: Policy, message: str, *, merge: bool = False, email: str = "",
                   subject_only: bool = False) -> dict:
    message = message.replace("\r\n", "\n")
    lines = message.splitlines()
    subject = lines[0] if lines else ""
    settings = rules.data
    issues = []
    if subject != subject.strip() or len(subject) > settings["max_subject"] or any(not c.isprintable() for c in subject):
        issues.append("subject-format-or-length")
    trailers = message_trailers(message)
    breaking_footer = any(re.match(r"BREAKING(?: CHANGE|-CHANGE):[ \t]+\S", line) for line in trailers)
    if any(re.match(r"BREAKING(?: CHANGE|-CHANGE):", line) and line not in trailers for line in lines[1:]):
        issues.append("invalid-breaking-footer")
    if merge and settings["merge"] == "native" and NATIVE_MERGE.fullmatch(subject):
        names = settings["types"].get("merge", [])
        return {"ok": not issues, "issues": issues, "kind": "native-merge", "type": "merge", "scope": None,
                "emoji": rules.emoji(names[0]) if names else None, "breaking": breaking_footer}
    if any(email == entry["email"] and subject in entry["subjects"] for entry in settings["automatic"]):
        return {"ok": not issues, "issues": issues, "kind": "automatic", "type": None, "scope": None,
                "emoji": None, "breaking": breaking_footer}
    match = SUBJECT.fullmatch(subject)
    if not match:
        return {"ok": False, "issues": [*issues, "expected-gitmoji-conventional-subject"], "kind": "invalid",
                "type": None, "scope": None, "emoji": None, "breaking": breaking_footer}
    emoji, kind, scope, bang, _ = match.groups()
    emoji_name, invalid = qualification(rules, emoji, kind, scope, bool(bang or breaking_footer))
    issues.extend(invalid)
    if settings.get("breaking_gitmoji") and (bang or breaking_footer) and emoji_name != "boom":
        issues.append("breaking-marker-requires-boom")
    if settings.get("breaking_gitmoji") and breaking_footer and not bang:
        issues.append("breaking-marker-requires-bang")
    return {"ok": not issues, "issues": issues, "kind": "conventional", "type": kind, "scope": scope,
            "emoji": emoji if emoji_name else None, "breaking": bool(bang or breaking_footer)}


def history(root: Path, rules: Policy, *, at: str | None = None) -> list[str]:
    require_full_history(root)
    head = at or revision(root, f"refs/heads/{rules.data['main_branch']}", empty=False)
    return output(root, "rev-list", "--first-parent", "--reverse", head).splitlines()


def empty_main(root: Path, rules: Policy) -> bool:
    return revision(root, "HEAD", empty=True) is None and (
        output(root, "symbolic-ref", "HEAD").strip() == f"refs/heads/{rules.data['main_branch']}"
    )


def boundary(sequence: list[str], after: str | None) -> int:
    if after is None:
        return 0
    if not SHA.fullmatch(after) or after not in sequence:
        raise Error("Coverage boundary is no longer on the first-parent chain. Check for rewritten history.")
    return sequence.index(after) + 1


def committed_message(root: Path, rules: Policy, item: Commit) -> dict:
    result = message_result(rules, item.message, merge=len(item.parents) > 1, email=item.email)
    cutoff = rules.data.get("breaking_gitmoji_after")
    strict = rules.data.get("breaking_gitmoji", False)
    if strict and cutoff and query(root, "merge-base", "--is-ancestor", item.sha, cutoff).returncode == 0:
        strict = False
        result["issues"] = [issue for issue in result["issues"]
                            if issue not in {"breaking-marker-requires-boom", "breaking-marker-requires-bang"}]
        result["ok"] = not result["issues"]
    if item.sha in rules.data.get("historical_gitmoji_mismatches", []):
        result["issues"] = [issue for issue in result["issues"] if issue != "gitmoji-type-mismatch"]
        result["ok"] = not result["issues"]
    return result | {"breaking_gitmoji": strict}


def validate_items(root: Path, rules: Policy, shas: list[str]) -> dict:
    invalid = []
    for sha in shas:
        item = commit(root, sha)
        result = committed_message(root, rules, item)
        if not result["ok"]:
            invalid.append({"sha": sha, "issues": result["issues"]})
    return {"ok": not invalid, "checked": len(shas), "invalid": invalid}


def validate_text(root: Path, rules: Policy, path: Path, *, hook: bool) -> dict:
    raw = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    if not hook:
        return message_result(rules, raw)
    git_path = Path(output(root, "rev-parse", "--path-format=absolute", "--git-path", "MERGE_HEAD").strip())
    ident = output(root, "var", "GIT_AUTHOR_IDENT")
    email = re.search(r"<([^<>]+)>", ident)
    comment = query(root, "config", "--get", "core.commentChar")
    char = comment.stdout.strip() if not comment.returncode else "#"
    cleanup = query(root, "config", "--get", "commit.cleanup").stdout.strip()
    strip_comments = cleanup == "strip" or (cleanup in ("", "default") and os.environ.get("GIT_EDITOR") != ":")
    raw = "\n".join(
        line for line in raw.splitlines() if not (strip_comments and len(char) == 1 and line.startswith(char))
    ).strip("\n")
    return message_result(rules, raw, merge=git_path.is_file(), email=email[1] if email else "")


def hook_action(project: Project, operation: str, *, plan: bool, pre_push: bool = False) -> dict:
    root = repo(project)
    custom = query(root, "config", "--get", "core.hooksPath")
    if custom.returncode != 1:
        raise Error("An existing core.hooksPath or Git configuration error prevents automatic hook management")
    common = Path(output(root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())
    relative = "hooks/pre-push" if pre_push else "hooks/commit-msg"
    script = PRE_PUSH_HOOK if pre_push else HOOK
    hook = scoped(common, relative)
    current = hook.read_bytes() if hook.is_file() else None
    if linked(hook) or (hook.exists() and current != script):
        raise Error(f"The {hook.name} hook already belongs to the project. Preserve it and wire in blueprint explicitly.")
    install = operation == "install"
    change = (current is None) if install else (current == script)
    if change and not plan:
        if install:
            hook.parent.mkdir(parents=True, exist_ok=True)
            with hook.open("xb") as stream:
                stream.write(script)
            try:
                hook.chmod(0o755)
            except OSError:
                hook.unlink()
                raise
        else:
            hook.unlink()
    return {"ok": True, "plan": plan, "operation": operation, "changed": change and not plan,
            "would_change": change, "hook": relative}
