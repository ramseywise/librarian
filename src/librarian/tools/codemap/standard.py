"""Engineering standard: generate the checklist and the parity page from a manifest.

The manifest is the source of truth: ``practices.yaml`` (one record per practice) and
``assessments/<repo>.yaml`` (one status per practice per repo). ``checklist.md`` and
``parity.md`` are written from them and are never edited by hand.

    uv run python -m librarian.tools.codemap.standard            # check, then write both pages
    uv run python -m librarian.tools.codemap.standard --check    # check only
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

import yaml

DEFAULT_DIR = Path(".codemap_watch/audits/standard")

APPLIES = {"U", "C", "R", "ref"}
STAGES = ["scope", "plan", "exp", "deliver", "deploy", "monitor"]
VERIFICATION = {"automated", "integration", "review", "operational", "documented"}
SEVERITY = {"blocking", "warning", "advisory"}
EVIDENCE = ["code", "test", "integration", "operational"]
STATUS = {"yes", "partial", "no", "n/a", "not assessed"}
BACKLOG_WORDS = {"untracked", "none", "ref-only"}
SYMBOL = {"yes": "Y", "partial": "P", "no": "N", "n/a": "-", "not assessed": "?"}


def load(root: Path) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    """Read the practices file and every assessment file under ``root``."""
    manifest = yaml.safe_load((root / "practices.yaml").read_text(encoding="utf-8"))
    assessments = {}
    for path in sorted((root / "assessments").glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        assessments[data["repo"]] = data
    return manifest, assessments


def check(manifest: dict[str, Any], assessments: dict[str, dict[str, Any]]) -> list[str]:
    """Return every problem found in the manifest and the assessments."""
    errors: list[str] = []
    groups = {g["id"] for g in manifest["groups"]}
    ids = [p["id"] for p in manifest["practices"]]
    errors += [f"duplicate id {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    known = set(ids)
    for p in manifest["practices"]:
        pid = p["id"]
        if p["group"] not in groups:
            errors.append(f"{pid}: unknown group {p['group']}")
        if p["applies"]["kind"] not in APPLIES:
            errors.append(f"{pid}: applies.kind {p['applies']['kind']}")
        if p["applies"]["kind"] in {"C", "R"} and not p["applies"].get("when"):
            errors.append(f"{pid}: a conditional or risk-based row needs applies.when")
        errors += [f"{pid}: stage {s}" for s in p["stages"] if s not in STAGES]
        errors += [f"{pid}: verification {v}" for v in p["verification"] if v not in VERIFICATION]
        missing = [v for v in p["required_for_yes"] if v not in p["verification"]]
        errors += [f"{pid}: required_for_yes {v} is not in verification" for v in missing]
        if not p["required_for_yes"]:
            errors.append(f"{pid}: required_for_yes is empty")
        if p["evidence_required"] not in EVIDENCE:
            errors.append(f"{pid}: evidence_required {p['evidence_required']}")
        if p["severity"] not in SEVERITY:
            errors.append(f"{pid}: severity {p['severity']}")
        errors += [
            f"{pid}: dependency {d} does not exist" for d in p["dependencies"] if d not in known
        ]
        backlog = p["backlog"]
        if isinstance(backlog, str) and backlog not in BACKLOG_WORDS:
            errors.append(f"{pid}: backlog {backlog}")
        if (backlog == "ref-only") != (p["applies"]["kind"] == "ref"):
            errors.append(f"{pid}: ref-only backlog and ref applicability go together")
    for repo, data in assessments.items():
        for row in data["rows"]:
            if row["id"] not in known:
                errors.append(f"{repo}: assessment of unknown id {row['id']}")
            if row["status"] not in STATUS:
                errors.append(f"{repo} {row['id']}: status {row['status']}")
            if row.get("evidence") not in {None, *EVIDENCE}:
                errors.append(f"{repo} {row['id']}: evidence {row['evidence']}")
    return errors


def wording_version(practice: dict[str, Any]) -> int:
    """The latest version in which the row's wording or applicability changed."""
    return max((c["version"] for c in practice["change_history"]), default=1)


def cell(practice: dict[str, Any], row: dict[str, Any] | None) -> tuple[str, str]:
    """Return the matrix cell and how it counts: yes, short, other, skip."""
    if row is None or row["status"] == "not assessed":
        return "?", "skip"
    status = row["status"]
    if status == "n/a":
        return "-", "skip"
    text = SYMBOL[status]
    counts = "other"
    if status == "yes":
        evidence = row.get("evidence")
        met = evidence is not None and EVIDENCE.index(evidence) >= EVIDENCE.index(
            practice["evidence_required"]
        )
        counts = "yes" if met else "short"
        if not met:
            text += "~"
    if row["version"] < wording_version(practice):
        text += "*"
    return text, counts


def _backlog(value: list[str] | str) -> str:
    return ", ".join(value) if isinstance(value, list) else value


def _applies(applies: dict[str, Any]) -> str:
    return applies["kind"] if not applies.get("when") else f"{applies['kind']}: {applies['when']}"


def _esc(text: str) -> str:
    return text.replace("|", "\\|")


def render_checklist(
    manifest: dict[str, Any], assessments: dict[str, dict[str, Any]], intro: str
) -> str:
    """The human-readable checklist, generated from the manifest."""
    practices = manifest["practices"]
    out = [intro.rstrip().replace("{version}", str(manifest["version"])), ""]
    for group in manifest["groups"]:
        out += [f"## {group['id']}. {group['title']}", ""]
        if group.get("note"):
            out += [group["note"], ""]
        out += [
            "| ID | Practice | Applies | Stage | Check | Verified by (bold: needed for `yes`) | Severity | Depends on | Taught in | Reference | Backlog |",
            "|---|---|---|---|---|---|---|---|---|---|---|",
        ]
        for p in (p for p in practices if p["group"] == group["id"]):
            verified = ", ".join(
                f"**{v}**" if v in p["required_for_yes"] else v for v in p["verification"]
            )
            fields = [
                p["id"],
                _esc(p["requirement"]),
                _esc(_applies(p["applies"])),
                ", ".join(p["stages"]),
                _esc(p["check"]),
                verified,
                p["severity"],
                ", ".join(p["dependencies"]) or "-",
                p["course_mapping"],
                _esc("; ".join(p["references"]) or "none recorded"),
                _backlog(p["backlog"]),
            ]
            out.append("| " + " | ".join(fields) + " |")
        out.append("")
    assessed = {
        r["id"] for d in assessments.values() for r in d["rows"] if r["status"] != "not assessed"
    }
    everywhere = [
        p["id"]
        for p in practices
        if all(
            any(r["id"] == p["id"] and r["status"] != "not assessed" for r in d["rows"])
            for d in assessments.values()
        )
    ]
    by_severity = {s: sum(p["severity"] == s for p in practices) for s in sorted(SEVERITY)}
    untracked = [p["id"] for p in practices if p["backlog"] == "untracked"]
    out += [
        "## What is assessed so far",
        "",
        "Generated from the manifest and the assessment records.",
        "",
        f"- The standard has {len(practices)} rows in {len(manifest['groups'])} groups: "
        + ", ".join(f"{n} {s}" for s, n in by_severity.items())
        + ".",
        f"- {len(assessed)} rows have an assessment record in at least one repo; {len(everywhere)} have one in all {len(assessments)}.",
        "- A row is `not assessed` in a repo unless that repo's assessment record gives it a status and evidence. "
        "A reference in this checklist does not establish that the referenced project meets the practice.",
        "- An assessment made against older wording is marked `*` in `parity.md` and needs to be repeated before it counts.",
        f"- Rows that need a backlog item (`untracked`): {', '.join(untracked) or 'none'}.",
        "",
    ]
    return "\n".join(out)


def render_parity(
    manifest: dict[str, Any], assessments: dict[str, dict[str, Any]], intro: str, notes: str
) -> str:
    """The parity matrix, generated from the assessment records."""
    repos = [r for r in manifest["repos"] if r in assessments]
    lookup = {repo: {row["id"]: row for row in assessments[repo]["rows"]} for repo in repos}
    out = [intro.rstrip(), "", "## Matrix", ""]
    out += [
        "| ID | Practice (short) | Sev | " + " | ".join(repos) + " |",
        "|---|---|---|" + "---|" * len(repos),
    ]
    totals = {repo: {"yes": 0, "short": 0, "other": 0} for repo in repos}
    blocking = {repo: [] for repo in repos}
    recheck = {repo: [] for repo in repos}
    for p in manifest["practices"]:
        cells = []
        for repo in repos:
            row = lookup[repo].get(p["id"])
            text, counts = cell(p, row)
            cells.append(text)
            if counts != "skip" and p["applies"]["kind"] != "ref":
                totals[repo][counts] += 1
                if p["severity"] == "blocking" and row is not None and row["status"] == "no":
                    blocking[repo].append(p["id"])
            if text.endswith("*"):
                recheck[repo].append(p["id"])
        out.append(
            f"| {p['id']} | {_esc(p['short'])} | {p['severity'][0]} | " + " | ".join(cells) + " |"
        )

    def total(repo: str, key: str) -> str:
        return str(totals[repo][key])

    out.append("| | **yes, evidence met** | | " + " | ".join(total(r, "yes") for r in repos) + " |")
    out.append(
        "| | **yes, evidence short (`~`)** | | "
        + " | ".join(total(r, "short") for r in repos)
        + " |"
    )
    out.append(
        "| | **applicable and assessed** | | "
        + " | ".join(str(sum(totals[r].values())) for r in repos)
        + " |"
    )
    out += ["", "## Blocking rows answered `no`", ""]
    out += [f"- **{repo}**: {', '.join(blocking[repo]) or 'none'}" for repo in repos]
    out += ["", "## Assessed against older wording (`*`), to repeat", ""]
    out += [f"- **{repo}**: {', '.join(recheck[repo]) or 'none'}" for repo in repos]
    for title, key in (("Wrong today", "wrong_today"), ("What each repo could lend", "could_lend")):
        out += ["", f"## {title}", ""]
        for repo in repos:
            items = assessments[repo].get(key) or []
            out += [f"### {repo}", ""] + ([f"- {i}" for i in items] or ["- none found"]) + [""]
    out += ["## Evidence for each status", ""]
    for repo in repos:
        out += [
            f"### {repo}",
            "",
            "| ID | Status | Evidence | Where | Finding |",
            "|---|---|---|---|---|",
        ]
        for row in assessments[repo]["rows"]:
            if row.get("note"):
                fields = [
                    row["id"],
                    row["status"],
                    row.get("evidence") or "-",
                    row.get("path") or "-",
                    row["note"],
                ]
                out.append("| " + " | ".join(_esc(str(f)) for f in fields) + " |")
        out.append("")
    out += [notes.rstrip(), ""]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    """Check the manifest and, unless ``--check`` is given, write both pages."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").strip().splitlines()[0])
    parser.add_argument("--dir", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--check", action="store_true", help="validate only, write nothing")
    args = parser.parse_args(argv)
    manifest, assessments = load(args.dir)
    errors = check(manifest, assessments)
    for error in errors:
        print(f"ERROR {error}", file=sys.stderr)
    if errors:
        return 1
    if not args.check:

        def text(name: str) -> str:
            return (args.dir / name).read_text(encoding="utf-8")

        out = args.dir.parent
        (out / "checklist.md").write_text(
            render_checklist(manifest, assessments, text("checklist-intro.md")), encoding="utf-8"
        )
        (out / "parity.md").write_text(
            render_parity(manifest, assessments, text("parity-intro.md"), text("parity-notes.md")),
            encoding="utf-8",
        )
    print(f"{len(manifest['practices'])} practices, {len(assessments)} repos, ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
