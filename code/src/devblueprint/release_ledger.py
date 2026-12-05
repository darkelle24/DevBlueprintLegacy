"""Project-owned release metadata and deterministic changelog views."""

from __future__ import annotations

import re
from contextlib import nullcontext
from functools import lru_cache

import yaml

from . import changelog, changelog_redirects, changelog_references, git_standard as git, release_roadmap, versions
from .core import Error, Project, bundled, check, parse_yaml, portable, read_yaml


DEFAULTS = ".blueprint/git/release-defaults.yml"
RELEASE_STATES = {"published", "historical"}
ARCHIVE_HEADING = re.compile(r"(?m)^## v?([0-9][0-9A-Za-z.+-]*)[ \t]*$")


class LedgerDumper(yaml.SafeDumper):
    pass


def literal_multiline(dumper, value):
    style = "|" if "\n" in value else None
    return dumper.represent_scalar("tag:yaml.org,2002:str", value, style=style)


LedgerDumper.add_representer(str, literal_multiline)


def serialize(data: dict) -> str:
    return yaml.dump(data, Dumper=LedgerDumper, allow_unicode=True, sort_keys=False)


def source_path(project: Project) -> str:
    return f"{project.logical('configuration')}/releases.yml"


@lru_cache(maxsize=1)
def defaults() -> dict:
    return read_yaml(bundled(DEFAULTS))


def settings(ledger: dict) -> dict:
    override = ledger.get("policy", {})
    result = defaults() | override
    for key in ("emoji", "categories", "audit"):
        result[key] = defaults()[key] | override.get(key, {})
    if set(result["emoji"]) != set(defaults()["emoji"]) or len({
        git.normalize_emoji(glyph) for glyph in result["emoji"].values()
    }) != len(result["emoji"]):
        raise Error("Release emojis must use distinct glyphs and known identifiers")
    if any(not re.fullmatch(r"[\u2190-\u27ff\U0001f000-\U0001faff][\u200d\ufe0f\u2190-\u27ff\U0001f000-\U0001faff]*", glyph)
           for glyph in result["emoji"].values()):
        raise Error("Release glyphs must be Unicode emoji")
    return result


def load(project: Project, at: str | None = None) -> dict | None:
    relative = source_path(project)
    path = project.path(relative)
    text = changelog.snapshot(project.root, at, relative) if at else (
        path.read_text(encoding="utf-8-sig") if path.is_file() else None
    )
    if text is None:
        return None
    data = parse_yaml(text, relative)
    validate(data)
    return data


def validate(data: dict) -> None:
    check("release-ledger", data)
    policy = settings(data)
    targets = set(data["versions"]) | ({data["target"]} if "target" in data else set())
    for value in targets:
        target_version(value, policy)
    for value in data.get("deployments", {}):
        target_version(value, policy)
    for family in data.get("series", {}):
        if not re.fullmatch(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.x", family):
            raise Error(f"Invalid release series: {family}")
    for alias, value in data.get("aliases", {}).items():
        if not re.fullmatch(r"v?(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)", alias):
            raise Error(f"Invalid historical version alias: {alias}")
        if value not in data["versions"] or data["versions"][value]["status"] != "historical":
            raise Error(f"Alias {alias} must refer to a historical record")
    seen_precedence = set()
    for value, item in data["versions"].items():
        version = versions.require(value)
        precedence = (version.major, version.minor, version.patch, version.prerelease)
        if precedence in seen_precedence:
            raise Error(f"Multiple ledger versions share SemVer precedence: {value}")
        seen_precedence.add(precedence)
        if previous := item.get("previous"):
            if not versions.require(previous) < version:
                raise Error(f"Previous release must precede {value}")
        if version.prerelease:
            if item.get("final") != f"{version.major}.{version.minor}.{version.patch}":
                raise Error(f"{value} must reference its final version")
        elif "final" in item:
            raise Error(f"Stable release {value} cannot declare a final target")
        if item.get("allocation") and (version.prerelease or versions.kind(version) == "MAJOR"
                                       or not (item.get("features") and item.get("milestone"))):
            raise Error(f"An allocation requires a stable minor or patch, features and a milestone: {value}")
        if item["status"] == "published" and not {"tag", "commit", "through", "date", "summary"} <= item.keys():
            raise Error(f"Publication evidence is incomplete for {value}")
        if item["status"] == "published" and not item["summary"]:
            raise Error(f"Release summary is required for {value}")
        if item["status"] == "published" and policy.get("require_publication_receipt") and not item.get("publication_url"):
            raise Error(f"Publication receipt is required for {value}")
        if item["status"] not in RELEASE_STATES and {"tag", "commit", "date"} & item.keys():
            raise Error(f"Publication evidence belongs to published or historical versions: {value}")
        if "publication_url" in item and (item["status"] != "published" or item["through"] != item["commit"]):
            raise Error(f"A publication receipt requires the tagged commit as its boundary: {value}")
        for module_version in item.get("modules", {}).values():
            versions.require(module_version)
    for change, item in data.get("changes", {}).items():
        for target in item["targets"]:
            target_version(target, policy)
        published = item.get("released_in")
        if published and (published not in item["targets"] or published not in data["versions"]
                          or data["versions"][published]["status"] != "published"
                          or change not in data["versions"][published].get("openspec", [])):
            raise Error(f"Invalid release association for OpenSpec change {change}")
    for value, trace in data.get("roadmap_publications", {}).items():
        if data["versions"].get(value, {}).get("status") != "published" or not release_roadmap.eligible(value):
            raise Error(f"Roadmap trace requires a stable major or minor publication: {value}")
        for item in trace["milestones"].values():
            portable(item["path"])
            if item["progress"]["validated"] > item["progress"]["total"]:
                raise Error(f"Invalid milestone progress in release {value}")
        for key, item in trace["features"].items():
            for path in [item["path"], item["parent"]["path"], *item["evidence"]]:
                portable(path)
            if item["parent"]["id"] != key.rsplit("-", 1)[0]:
                raise Error(f"Roadmap parent mismatch in release {value}: {key}")
    for sha, entry in data["entries"].items():
        content = entry["markdown"]
        if "<!-- blueprint:" in content:
            embedded, issues = changelog.entries(f"<!-- blueprint:commit {sha} -->\n{content}\n{changelog.END}\n")
            if issues or set(embedded) != {sha}:
                raise Error(f"Unexpected changelog marker inside entry {sha}")
        if sha in entry.get("commits", []):
            raise Error(f"Entry {sha} repeats its integration SHA")


def target_version(value: str, policy: dict):
    version = versions.require(value)
    if version.prerelease and (len(version.prerelease) != 2
                               or version.prerelease[0] not in policy["channels"]
                               or not version.prerelease[1].isdigit()
                               or int(version.prerelease[1]) < 1):
        raise Error(f"Use a configured pre-release channel followed by a positive sequence: {value}")
    return version


def positions(sequence: list[str]) -> dict[str, int]:
    return {sha: index for index, sha in enumerate(sequence)}


def ordered_entries(data: dict, index: dict[str, int]) -> list[str]:
    return sorted(data["entries"], key=lambda sha: (index.get(sha, -1), sha), reverse=True)


def projection(data: dict, index: dict[str, int]) -> str:
    parts = [data.get("prefix", f"# {data.get('title', 'Journal des changements')}\n\n## À paraître\n\n")]
    covered = {oid for sha, item in data["entries"].items() if sha in index and item.get("consolidation")
               for oid in item.get("commits", [])}
    for sha in ordered_entries(data, index):
        if sha not in index and sha in covered:
            continue
        parts.append(f"<!-- blueprint:commit {sha} -->\n")
        parts.append(data["entries"][sha]["markdown"])
        if not parts[-1].endswith("\n"):
            parts.append("\n")
    parts.extend((changelog.END + "\n", data.get("legacy_archive", "")))
    return "".join(parts)


def preserves_adoption(before: str, data: dict, index: dict[str, int], *, allow_correction: bool = False) -> bool:
    if changelog.END not in before and not changelog.entries(before)[0]:
        return not before or data.get("prefix", "") + data.get("legacy_archive", "") == before
    return changelog.preserves_log(before, projection(data, index), allow_correction=allow_correction)


def preserves_published(before: dict, after: dict, *, allow_correction: bool = False) -> bool:
    if any(after.get("roadmap_publications", {}).get(value) != trace
           for value, trace in before.get("roadmap_publications", {}).items()):
        return False
    closed = before.get("editorial_cycles", {}).get("closed")
    replacement_cycle = after.get("editorial_cycles", {}).get("closed", {})
    if closed and (closed["through"] != replacement_cycle.get("through")
                   or not allow_correction and closed != replacement_cycle):
        return False
    for value, record in before["versions"].items():
        if record["status"] not in RELEASE_STATES:
            continue
        replacement = after["versions"].get(value, {})
        if allow_correction:
            immutable = ("status", "through", "tag", "commit", "date", "publication_url")
            if any(record.get(key) != replacement.get(key) for key in immutable):
                return False
        elif record != replacement:
            return False
    return True


def publication_boundaries(data: dict, index: dict[str, int]) -> tuple[dict, list[str]]:
    records = sorted(data["versions"].items(), key=lambda pair: versions.require(pair[0]))
    verified = {}
    invalid = []
    last = -1
    for value, item in records:
        if item["status"] != "published":
            continue
        cutoff = index.get(item["through"], -1)
        if cutoff < 0 or cutoff <= last:
            invalid.append(value)
            continue
        verified[value] = item
        last = cutoff
    return verified, invalid


def released(data: dict, index: dict[str, int]) -> list[tuple[str, dict]]:
    verified, invalid = publication_boundaries(data, index)
    if invalid:
        raise Error(f"Release boundary for {invalid[0]} is missing or out of order on first-parent history")
    return list(verified.items())


def editorial_cutoff(data: dict, index: dict[str, int]) -> int:
    cycles = data.get("editorial_cycles")
    if not cycles:
        return -1
    through = cycles["closed"]["through"]
    if through not in index:
        raise Error("Closed development cycle boundary is missing from first-parent history")
    return index[through]


def assignment(data: dict, index: dict[str, int]) -> dict[str, str | None]:
    boundaries = [(index[item["through"]], version) for version, item in released(data, index)]
    result = {}
    boundary = 0
    cutoff = editorial_cutoff(data, index)
    for sha in reversed(ordered_entries(data, index)):
        if cutoff >= 0 and index.get(sha, -1) <= cutoff:
            result[sha] = None
            continue
        while boundary < len(boundaries) and index.get(sha, -1) > boundaries[boundary][0]:
            boundary += 1
        result[sha] = boundaries[boundary][1] if boundary < len(boundaries) else None
    return result


def archive_sections(data: dict) -> tuple[str, dict[str, str]]:
    archive = data.get("legacy_archive", "")
    matches = list(ARCHIVE_HEADING.finditer(archive))
    sections = {}
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(archive)
        value = data.get("aliases", {}).get(match[1], match[1])
        if value not in data["versions"] or data["versions"][value]["status"] != "historical":
            raise Error(f"Archive heading has no historical version record: {match[1]}")
        if value in sections:
            raise Error(f"Duplicate archive section for {value}")
        sections[value] = archive[match.end():end].strip("\n")
    return archive[:matches[0].start()] if matches else archive, sections


def display_entry(entry: dict, *, level: int | None) -> str:
    rendered = []
    fence = None
    depth = None
    for line in entry["markdown"].strip("\n").splitlines():
        if match := re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line):
            token, suffix = match.groups()
            if fence is None:
                fence = token
            elif token.startswith(fence) and not suffix.strip():
                fence = None
        elif level and fence is None and (match := re.match(r"^(#{2,6})( .*)$", line)):
            if depth is None:
                depth = level - len(match[1])
            heading = max(level, len(match[1]) + depth)
            line = "#" * heading + match[2] if heading <= 6 else f"**{match[2].strip()}**"
        elif level and fence is None and line == "**BREAKING CHANGE**":
            line = "💥 **BREAKING CHANGE**"
        rendered.append(line)
    return "\n".join([*rendered, *disclosure_lines(entry)])


def disclosure_lines(item: dict) -> list[str]:
    labels = {"contract": "Contrat public", "manual_action": "🛠️ Intervention manuelle",
              "deprecation": "🗑️ Dépréciation", "backward_compatibility": "🦖 Rétrocompatibilité"}
    notes = []
    for note in item.get("compatibility_notes", []):
        text = f"- {labels[note['kind']]} · {note['description']}"
        references = [f"📖 [Référence]({path})" for path in note.get("references", [])]
        notes.append(" · ".join([text, *references]))
    return ["", *notes] if notes else []


def version_section(value: str, item: dict, policy: dict, *, trace=None, path="CHANGELOG.md") -> list[str]:
    version = versions.require(value)
    previous = versions.parse(item.get("previous"))
    kind = versions.kind(version, previous)
    if not version.prerelease and previous and previous.prerelease and previous.truncate() == version.truncate():
        kind = versions.kind(version)
    status = {"historical": " — archive éditoriale", "published": " — Publiée"}.get(item["status"], "")
    lines = [f"### {policy['emoji'][kind]} v{value} — {kind}{status}"]
    if item.get("summary"):
        lines += ["", "#### Résumé", "", *item["summary"]]
    if trace:
        lines += release_roadmap.section(trace, path)
    lines += compatibility_lines(item)
    for key, label in (("major_justification", "Justification de l’évolution majeure"),
                       ("generation_changes", "Depuis la génération précédente"),
                       ("release_changes", "Nouveautés propres à cette release")):
        if value := item.get(key):
            lines += ["", f"#### {label}", ""]
            lines += [value] if isinstance(value, str) else [f"- {line}" for line in value]
    if item["status"] == "historical" and not item.get("tag"):
        lines += ["", "Métadonnées de publication non renseignées dans l’historique."]
    labels = {"date": "Publication", "tag": "Tag Git", "commit": "Commit",
              "previous": "Version précédente", "milestone": "Jalon", "final": "Version finale",
              "compatibility": "Compatibilité"}
    fields = [f"- {label} · `{item[key]}`" for key, label in labels.items() if key in item]
    if item.get("modules"):
        fields.extend(f"- Module `{name}` · `{version}`" for name, version in sorted(item["modules"].items()))
    for key, label in (("migrations", "Migration"), ("audits", "Audit"), ("references", "Référence"),
                       ("openspec", "OpenSpec"), ("issues", "Problème connu"), ("limitations", "Limitation")):
        fields.extend(f"- {label} · {value}" for value in item.get(key, []))
    if fields:
        lines += ["", *fields]
    if item.get("publication_url"):
        lines += [f"- [Preuve de publication]({item['publication_url']})"]
    return lines


def compatibility_lines(item: dict) -> list[str]:
    lines = []
    if item.get("compatibility") == "breaking":
        lines += ["", "💥 **BREAKING CHANGE**"]
    lines += disclosure_lines(item)
    if item.get("features"):
        lines += ["", "Fonctionnalités · " + ", ".join(item["features"])]
    for migration in item.get("migration_details", []):
        requirement = "obligatoire" if migration["required"] else "facultative"
        mode = {"automatic": "automatique", "assisted": "assistée", "manual": "manuelle"}[migration["mode"]]
        lines += ["", f"- 🛠️ Migration {requirement} · {mode}",
                  f"  - Versions concernées · {migration['affected_versions']}",
                  f"  - Éléments affectés · {migration['affected_components']}",
                  f"  - Sans migration · {migration['impact']}",
                  f"  - Prérequis · {migration['prerequisites']}",
                  f"  - Validation · {migration['validation']}",
                  f"  - Risques résiduels · {migration['residual_risk']}"]
        if "command" in migration:
            lines.append(f"  - Commande · `{migration['command']}`")
        if "guide" in migration:
            lines.append(f"  - 📖 [Guide de migration]({migration['guide']})")
    return lines


def native_navigation(data, periods):
    editorial = [f"# {data.get('title', 'Journal des changements')}", data.get("prefix", ""),
                 data.get("legacy_archive", ""), *data.get("series", {}).values()]
    cycles = data.get("editorial_cycles", {})
    editorial.extend((cycles.get("current", ""), *[value for key, value in cycles.get("closed", {}).items()
                                                     if key in {"heading", "overview"}]))
    editorial.extend(entry["markdown"] for entry in data["entries"].values())
    for record in data.get("versions", {}).values():
        editorial.extend(record.get("summary", []))
        editorial.append(record.get("major_justification", ""))
    used = changelog.markdown_anchors("\n\n".join(editorial)) | {row["anchor"] for row in periods}
    for row in periods:
        title = f"Version {row['value']}"
        if changelog.markdown_slug(title) in used:
            title += f" (cycle {row['number'] + 1})"
        while (anchor := changelog.markdown_slug(title)) in used:
            title += " x"
        used.add(anchor)
        row.update(legacy_anchor=row["anchor"], anchor=anchor, title=title)


def version_link(period, text="V{}"):
    return f"[{text.format(period['value'])}](#{period['anchor']})"


def neighbors(periods, period, current):
    i = period["number"]
    links = [version_link(periods[i - 1], "← Version précédente : V{}")] if i else []
    if i + 1 < len(periods):
        links.append(version_link(periods[i + 1], "Version suivante : V{} →"))
    elif period is current:
        links.append("**Version actuelle**")
    return " · ".join(links)


def render(data: dict, index: dict[str, int], *, path="CHANGELOG.md") -> str:
    policy = settings(data)
    emoji = policy["emoji"]
    title = data.get("title", "Journal des changements")
    lines = [f"# {title}", "", "<!-- Généré depuis la source de releases du projet. -->",
             "<!-- markdownlint-disable MD024 -->", "", f"## {emoji['UNRELEASED']} UNRELEASED — Développement en cours"]
    cycles = data.get("editorial_cycles")
    current = (cycles or {}).get("current")
    target = data.get("target")
    candidate = data["versions"].get(target, {})
    active = candidate.get("status") in {"planned", "in-development"} and target not in data.get("deployments", {})
    lines += ["", f"Version candidate · `{target}`" if active else "Prochaine version non attribuée."]
    if current and active:
        # Older ledgers may supply editorial text, but cannot replace the heading.
        lines += ["", *["#" + line if line.startswith("## ") else line for line in current.strip().splitlines()]]
    if active and candidate.get("summary") and not current:
        lines += ["", "### Résumé de la cible", "", *[f"- {line}" for line in candidate["summary"]]]
    if active:
        lines += compatibility_lines(candidate)

    prefix = data.get("prefix", "").splitlines()
    editorial = [line for line in prefix[1:] if not line.startswith(("## À paraître", "<!-- markdownlint-"))]
    if "".join(editorial).strip():
        lines += ["", "\n".join(editorial).strip()]
    groups: dict[str | None, list[str]] = {}
    for sha, value in assignment(data, index).items():
        groups.setdefault(value, []).append(sha)

    def append_entries(shas, *, level=None):
        for sha in reversed(shas):
            lines.extend(("", f"<!-- blueprint:commit {sha} -->",
                          display_entry(data["entries"][sha], level=level)))

    unassigned = groups.get(None, [])
    cutoff = editorial_cutoff(data, index)
    pending = [sha for sha in unassigned if not cycles or index.get(sha, -1) > cutoff]
    lines += ["", "### Modifications depuis la dernière publication"]
    if pending:
        append_entries(pending, level=4)
    else:
        lines += ["", "Aucune modification documentée."]
    remainder, archive = archive_sections(data)
    available = [(value, item) for value, item in data["versions"].items() if item["status"] in RELEASE_STATES]
    ordered = sorted(available, key=lambda pair: versions.require(pair[0]), reverse=True)
    periods = []
    if data.get("native_navigation") and ordered:
        periods = [{"value": value, "anchor": "", "number": i} for i, (value, _) in enumerate(reversed(ordered))]
        native_navigation(data, periods)
    by_version = {row["value"]: row for row in periods}
    current_series = None
    generation = None

    def append_version(value, item):
        nonlocal generation, current_series
        version = versions.require(value)
        if version.major != generation:
            generation = version.major
            current_series = None
            lines.extend(["", "---", "", f"## {emoji['SERIES']} Génération V{generation}.0"])
        family = f"{version.major}.{version.minor}.x"
        if family != current_series:
            lines.extend(["", f"### {emoji['SERIES']} Série {family} — SERIES"])
            if description := data.get("series", {}).get(family):
                lines.extend(["", description])
            current_series = family
        section = version_section(value, item, policy, trace=data.get("roadmap_publications", {}).get(value), path=path)
        if period := by_version.get(value):
            section[:1] = [f"### {period['title']}", "", section[0][4:], "",
                           neighbors(periods, period, periods[-1])]
        lines.extend(["", *("#" + line if line.startswith("#") else line for line in section)])
        if value in archive:
            lines.extend(["", archive[value].lstrip("\n")])
        if groups.get(value):
            lines.extend(["", "**Modifications détaillées**"])
            append_entries(groups[value], level=5)

    for value, item in ordered:
        if not cycles or item["status"] == "published":
            append_version(value, item)
    deployments = [(value, items) for value, items in data.get("deployments", {}).items()
                   if data["versions"].get(value, {}).get("status") != "published"]
    if deployments:
        lines += ["", "---", "", "## Déploiements sans publication attestée"]
        for value, items in sorted(deployments, key=lambda row: versions.require(row[0]), reverse=True):
            lines += ["", f"### {value} · Déployée, publication non attestée", ""]
            for item in items:
                details = " · ".join(f"`{item[key]}`" for key in ("commit", "date") if key in item)
                lines.append(f"- {item['environment']} · {item['evidence']}" + (f" · {details}" if details else ""))
            record = data["versions"].get(value, {})
            if record.get("summary"):
                lines += ["", "#### Résumé", "", *[f"- {line}" for line in record["summary"]]]
            lines += compatibility_lines(record)
    if cycles:
        closed = cycles["closed"]
        lines += ["", "---", "", closed["heading"], "", closed["overview"].rstrip()]
        append_entries([sha for sha in unassigned if index.get(sha, -1) <= cutoff])
        if current and not active:
            lines += ["", "### Anciennes notes de cycle", "",
                      *[f"> {line}" if line else ">" for line in current.strip().splitlines()]]
        for value, item in ordered:
            if item["status"] == "historical":
                append_version(value, item)
    if remainder.strip():
        lines += ["", "---", "", "## Archives éditoriales", "", remainder.strip("\n")]
    return "\n".join(lines).rstrip() + "\n"


def version_navigation(data: dict, index: dict[str, int], read_version):
    versions_at, periods, used = {}, [], set()
    for sha in index:
        value, state = read_version(sha)
        if state != "known":
            versions_at[sha] = None
            continue
        if not periods or periods[-1]["value"] != value:
            anchor = "version-" + value.replace("+", "_build_")
            if anchor in used:
                anchor += "_at_" + sha
            used.add(anchor)
            periods.append({"value": value, "anchor": anchor, "entry": None, "start": sha, "number": len(periods)})
        period = periods[-1]
        if period["entry"] is None and sha in data["entries"]:
            period["entry"] = sha
        versions_at[sha] = period
    return versions_at, periods


def render_history(project: Project, rules: git.Policy, data: dict, index: dict[str, int], *, read_version=None, at=None) -> str:
    text = render_history_source(project, rules, data, index, read_version=read_version)
    path = rules.data["changelog"]["path"]
    redirects = changelog_redirects.verified(project, path, text, data.get("reference_redirects", {}), at)
    rendered = changelog_references.apply_display(text, data.get("reference_display", {}), redirects)
    return changelog_references.refresh_labels(
        rendered, changelog_references.Resolver(project, path, rendered, at))


def render_history_source(project: Project, rules: git.Policy, data: dict, index: dict[str, int], *, read_version=None,
                          generation=None, navigation=None) -> str:
    path = rules.data["changelog"]["path"]
    if not data.get("timeline"):
        return render(data, index, path=path)
    lookup = read_version or (lambda sha: changelog.version(project.root, rules, sha))
    head = next(reversed(index), None)
    versions_at, periods = navigation if navigation is not None else version_navigation(data, index, lookup)
    if navigation is None and data.get("native_navigation"):
        native_navigation(data, periods)
    majors = {p["number"]: versions.require(p["value"]).major for p in periods} if generation is not None else {}
    by_major = {}
    if majors:
        assigned = min(majors.values())
        for sha, period in versions_at.items():
            if period is not None:
                assigned = majors[period["number"]]
            by_major[sha] = assigned
    by_entry = {p["entry"]: p for p in periods if p["entry"] is not None}
    current = versions_at.get(head)
    publications = {}
    for value, trace in data.get("roadmap_publications", {}).items():
        record = data["versions"][value]
        period = versions_at.get(record["commit"])
        if period and period["value"] == value and any(trace[group] for group in release_roadmap.GROUPS):
            publications[period["number"]] = (record, trace)

    def heading(period, title):
        nav = neighbors(periods, period, current)
        if "title" in period:
            title = f"## {period['title']}"
        alias = period.get("legacy_anchor", period["anchor"])
        lines = ["<!-- markdownlint-disable-next-line MD033 -->", f'<a id="{alias}"></a>',
                 "", title, *(["", nav] if nav else [])]
        if published := publications.get(period["number"]):
            record, trace = published
            lines += ["", "### Résumé de publication", "", *record["summary"]]
            lines += release_roadmap.section(trace, path, level=3)
        return lines

    lines = [f"# {data.get('title', 'Journal des changements')}", "", "<!-- markdownlint-disable MD024 -->"]
    is_main = generation is None or (current and majors[current["number"]] == generation)
    if current and is_main:
        title = f"**Version actuelle : {version_link(current)}**"
        if current["number"]:
            title += " · " + version_link(periods[current["number"] - 1], "← Version précédente : V{}")
        lines += ["", "<!-- markdownlint-disable-next-line MD036 -->", title]
    elif is_main and rules.data["version"]["format"] != "none":
        lines += ["", "<!-- markdownlint-disable-next-line MD036 -->", "**Version actuelle : inconnue**"]
    lines += ["", "---"]
    empty_periods = {period["start"]: period for period in periods if period["entry"] is None}
    for sha in reversed(index):
        if generation is not None and by_major.get(sha) != generation:
            continue
        if period := empty_periods.get(sha):
            lines += ["", *heading(period, f"## 🔖 VERSION {period['value']}"), "", "Pas d’entrée documentée pour cette période."]
            continue
        if sha not in data["entries"]:
            continue
        text = display_entry(data["entries"][sha], level=2)
        if text.startswith("---\n") and lines[-1] == "---":
            text = text[4:].lstrip("\n")
        block = text.splitlines()
        if period := by_entry.get(sha):
            title = f"## 🔖 VERSION {period['value']}"
            if title in block:
                start = block.index(title)
                block[start:start + 1] = heading(period, title)
            else:
                lines += ["", *heading(period, title)]
        for i, line in enumerate(block):
            if line.startswith("Date : "):
                period = versions_at.get(sha)
                if period or rules.data["version"]["format"] != "none":
                    block[i] += " · Version : " + (version_link(period) if period else "inconnue")
                break
        lines += ["", f"<!-- blueprint:commit {sha} -->", *block]
    lines += ["", changelog.END]
    prefix = data.get("prefix", "").splitlines()
    editorial = "\n".join(line for line in prefix[1:] if line not in {"## À paraître", "## Unreleased"}).strip()
    cycles = data.get("editorial_cycles", {})
    if (generation is None or generation == min(majors.values())) and (
            editorial or cycles or data.get("legacy_archive", "").strip()):
        lines += ["", "---", "", "## Archives éditoriales"]
        if editorial:
            lines += ["", editorial]
        if cycles:
            lines += ["", cycles["closed"]["heading"], "", cycles["closed"]["overview"].rstrip()]
            if old := cycles.get("current"):
                lines += ["", *[f"> {line}" if line else ">" for line in old.strip().splitlines()]]
        lines += ["", data.get("legacy_archive", "").strip("\n")]
    return "\n".join(lines).rstrip() + "\n"


def migrate(project: Project, rules: git.Policy, sequence: list[str], *, apply: bool, timeline: bool = False) -> dict:
    source = project.path(source_path(project))
    target = project.path(rules.data["changelog"]["path"])
    if source == target:
        raise Error("The changelog and its source must use distinct paths")
    with project.project_lock() if apply else nullcontext():
        if source.exists():
            if timeline:
                from . import release_manager

                before = release_manager.require_ledger(project)
                data = before | {"timeline": True}
                text = render_history(project, rules, data, positions(sequence))
                changed = release_manager.write_views(project, rules, before, data, text,
                                                      positions=positions(sequence)) if apply else False
                return {"ok": True, "dry_run": not apply, "changed": changed, "source": source_path(project),
                        "markdown": text if not apply else None}
            raise Error("A release ledger already exists. Use changelog generate.")
        original_bytes = target.read_bytes() if target.is_file() else None
        original = original_bytes.decode("utf-8-sig").replace("\r\n", "\n") if original_bytes else ""
        blocks, issues = changelog.entries(original, preserve_fences=True)
        if issues:
            raise Error("Repair existing changelog markers before migration")
        match = re.search(changelog.MARKER.pattern, original, flags=re.MULTILINE)
        before, marker, archive = original.partition(changelog.END)
        if not marker and not match and (historical := ARCHIVE_HEADING.search(original)):
            before, archive = original[:historical.start()], original[historical.start():]
        prefix = (original[:match.start()] if match else before) or "# Journal des changements\n\n## À paraître\n\n"
        title = next((line[2:] for line in prefix.splitlines() if line.startswith("# ")), "Journal des changements")
        data = {"schema_version": 1, "policy": {"require_publication_receipt": True},
                "title": title, "prefix": prefix, "legacy_archive": archive,
                "entries": {sha: {"markdown": "\n".join(lines) + "\n"} for sha, lines in blocks.items()},
                "versions": {}}
        if timeline:
            data["timeline"] = True
        for heading in ARCHIVE_HEADING.finditer(data["legacy_archive"]):
            label = heading[1]
            version = label if versions.parse(label) else label + ".0"
            if not versions.parse(version):
                raise Error(f"Unrecognized archived version: {label}")
            if label != version:
                data.setdefault("aliases", {})[label] = version
            data["versions"][version] = {"status": "historical"}
            parsed = versions.require(version)
            if parsed.prerelease:
                data["versions"][version]["final"] = f"{parsed.major}.{parsed.minor}.{parsed.patch}"
        validate(data)
        index = positions(sequence)
        preserved = preserves_adoption(original, data, index)
        if not blocks.keys() <= index.keys() or not preserved:
            raise Error("Migration would alter changelog history or include a SHA outside first-parent history")
        generated = render_history(project, rules, data, index)
        if apply:
            from . import release_manager

            if source.exists() or (target.read_bytes() if target.exists() else None) != original_bytes:
                raise Error("Changelog changed during migration. Retry with the current files.")
            release_manager.write_views(project, rules, None, data, generated, positions=index)
    return {"ok": True, "dry_run": not apply, "source": source_path(project),
            "before": {"lines": len(original.splitlines()), "entries": len(blocks)},
            "after": {"lines": len(generated.splitlines()), "entries": len(data["entries"]),
                      "archived_versions": list(data["versions"]), "aliases": data.get("aliases", {})}}
