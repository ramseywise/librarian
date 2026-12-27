"""Review provenance and versions for the golden sets (issue #215).

A golden case counts as human-reviewed only when it carries both optional fields:

    reviewed_by   who checked it (a name)
    reviewed_on   the date, YYYY-MM-DD

A machine-written expectation is not the authority, so nothing here marks a case on its own: only
`mark`, run by a person, writes the two fields.

    uv run python -m evals.review status                       # reviewed / unreviewed per set
    uv run python -m evals.review mark chat chat-01 chat-02 --by NAME [--on YYYY-MM-DD]
    uv run python -m evals.review versions                     # the version of each set

Sets are named by the file stem without `golden_` (`adversarial`, `chat`, `codemap`, `courses`, `dataset`,
`grounding`, `multihop`, `uniform`), or by a path. Versions live in `golden_versions.json`, a
sidecar, because four of the sets are bare JSON lists that many loaders read.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

EVALS_DIR = Path(__file__).parent
VERSIONS_FILE = EVALS_DIR / "golden_versions.json"
SETS = {
    "adversarial": "golden_adversarial.json",
    "chat": "golden_chat.json",
    "codemap": "golden_codemap.json",
    "courses": "golden_courses.json",
    "dataset": "golden_dataset.json",
    "grounding": "golden_grounding.json",
    "multihop": "golden_multihop.json",
    "uniform": "golden_wiki_uniform.json",
}
# What the agent is expected to do with an input (`expected_behaviour`, optional on a case).
BEHAVIOURS = frozenset({"refuse", "abstain", "ask", "answer", "retry"})
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def validate_review(
    by: object, on: object, *, where: str = "case"
) -> tuple[str | None, str | None]:
    """The (reviewed_by, reviewed_on) of a case, or ValueError when they are malformed.

    Both absent is fine (unreviewed). One without the other, an empty name or a date that is not a
    real YYYY-MM-DD is an error: a half mark must not read as a review.
    """
    if by is None and on is None:
        return None, None
    if not isinstance(by, str) or not by.strip():
        raise ValueError(f"{where}: reviewed_by must be a non-empty name, with reviewed_on")
    if not isinstance(on, str) or not _DATE_RE.match(on):
        raise ValueError(f"{where}: reviewed_on must be YYYY-MM-DD, with reviewed_by")
    try:
        date.fromisoformat(on)
    except ValueError as exc:
        raise ValueError(f"{where}: reviewed_on is not a real date: {on}") from exc
    return by.strip(), on


def validate_behaviour(value: object, *, where: str = "case") -> str | None:
    """`expected_behaviour` (one of BEHAVIOURS) or None when absent; ValueError otherwise."""
    if value is None:
        return None
    if value not in BEHAVIOURS:
        raise ValueError(f"{where}: expected_behaviour must be one of {sorted(BEHAVIOURS)}")
    return str(value)


def case_review(raw: dict[str, Any]) -> tuple[str | None, str | None]:
    """`validate_review` over a raw case dict."""
    return validate_review(
        raw.get("reviewed_by"), raw.get("reviewed_on"), where=str(raw.get("id", "case"))
    )


def is_reviewed(by: str | None, on: str | None) -> bool:
    return bool(by and on)


def set_path(name: str) -> Path:
    """A set's file from its short name or a path."""
    if name in SETS:
        return EVALS_DIR / SETS[name]
    p = Path(name)
    if p.is_file():
        return p
    raise SystemExit(f"unknown golden set {name!r}; one of {', '.join(SETS)} or a path")


def raw_cases(raw: list[dict[str, Any]] | dict[str, Any]) -> list[dict[str, Any]]:
    """The case list of a parsed golden file: a bare list, or the `cases` / `questions` list."""
    if isinstance(raw, list):
        return raw
    for key in ("cases", "questions"):
        if key in raw:
            return raw[key]
    raise ValueError("golden file has no cases or questions list")


def golden_version(path: Path | str) -> str | None:
    """The version recorded for a golden file in `golden_versions.json`, None when unlisted."""
    if not VERSIONS_FILE.is_file():
        return None
    versions = json.loads(VERSIONS_FILE.read_text(encoding="utf-8"))
    value = versions.get(Path(path).name)
    return str(value) if value is not None else None


def review_counts(path: Path | str) -> dict[str, int]:
    """{"total", "reviewed"} for a golden file."""
    cases = raw_cases(json.loads(Path(path).read_text(encoding="utf-8")))
    reviewed = sum(is_reviewed(*case_review(c)) for c in cases)
    return {"total": len(cases), "reviewed": reviewed}


def golden_provenance(path: Path | str) -> dict[str, Any]:
    """What a baseline records about its golden set: version and per-case review counts."""
    try:
        counts = review_counts(path)
    except (ValueError, OSError):  # a baseline must still be written for an odd file
        counts = {"total": 0, "reviewed": 0}
    return {
        "golden_version": golden_version(path),
        "golden_cases_reviewed": counts["reviewed"],
        "golden_cases_total": counts["total"],
    }


def mark_reviewed(path: Path, case_ids: list[str], by: str, on: str | None = None) -> list[str]:
    """Write reviewed_by / reviewed_on on the named cases; returns the ids marked.

    Raises ValueError for an unknown id (nothing is written) or a malformed name or date.
    """
    stamp = on or date.today().isoformat()
    name, day = validate_review(by, stamp, where="mark")
    raw = json.loads(path.read_text(encoding="utf-8"))
    cases = {c["id"]: c for c in raw_cases(raw)}
    missing = [i for i in case_ids if i not in cases]
    if missing:
        raise ValueError(f"no such case in {path.name}: {', '.join(missing)}")
    for cid in case_ids:
        cases[cid]["reviewed_by"] = name
        cases[cid]["reviewed_on"] = day
    path.write_text(json.dumps(raw, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return list(dict.fromkeys(case_ids))


def status_text(names: list[str] | None = None) -> str:
    lines = [f"{'set':<12}{'version':<9}{'reviewed':>9}{'unreviewed':>12}{'total':>7}"]
    for name in names or list(SETS):
        path = set_path(name)
        c = review_counts(path)
        lines.append(
            f"{name:<12}{golden_version(path) or '-':<9}{c['reviewed']:>9}"
            f"{c['total'] - c['reviewed']:>12}{c['total']:>7}"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Review marks and versions of the golden sets.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("status", help="reviewed and unreviewed cases per set")
    st.add_argument("sets", nargs="*")
    mk = sub.add_parser("mark", help="mark cases as reviewed by a person (writes the file)")
    mk.add_argument("set")
    mk.add_argument("ids", nargs="+")
    mk.add_argument("--by", required=True, help="the reviewer's name")
    mk.add_argument("--on", default=None, help="YYYY-MM-DD (default: today)")
    sub.add_parser("versions", help="the version of each set")
    args = parser.parse_args(argv)

    try:
        if args.cmd == "status":
            print(status_text(args.sets or None))
        elif args.cmd == "versions":
            for name in SETS:
                print(f"{name}: {golden_version(set_path(name)) or '-'}")
        else:
            done = mark_reviewed(set_path(args.set), args.ids, args.by, args.on)
            print(f"marked {len(done)} case(s) reviewed by {args.by.strip()}: {', '.join(done)}")
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
