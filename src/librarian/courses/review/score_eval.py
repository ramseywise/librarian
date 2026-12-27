"""Score a reviewer's reports against the faults planted in its fixtures.

    librarian courses review score-eval drill-reviewer --cases cases.json --reports DIR [--reps N] [--model M] [--baseline] [--record]

Reads one report per case and repeat from <reports>: with --reps N (default 2) the files are
<case id>.<rep>.txt for rep 1..N, and a bare <case id>.txt counts as rep 1. It scores each case of that reviewer in the cases file (a JSON list of
{id, reviewer, planted: [{id, any: [...]}]}; the default is `logs/review/evals/cases.json`, gitignored,
since the fixtures are not part of this repo). A planted fault counts as caught when a
single finding mentions one of its `any` phrases, case-insensitively. A case with no planted faults is a clean control,
and every finding on it is a possible false positive to read by hand. Keyword matching only sorts reports for a person to
read; it doesn't judge whether a finding is right. A fault is "caught" only when every repeat caught it; one caught
in some repeats but not all is listed as unstable, and one caught in none as missed.
--record appends the score to `logs/review/evals/results.jsonl` (with the reviewer file's sha256, the model, reps and
caught per rep) and copies the reports to `logs/review/evals/reports/<date>/`. Old rows without those fields still parse.
--baseline scores a second arm from <case id>.baseline.<rep>.txt: the same fixtures reviewed by one general prompt with
no reviewer definition. It prints caught and clean-control findings for both arms and records one row per arm (`arm` is
"reviewer" or "baseline"; rows without `arm` are reviewer rows). If the baseline catches as much, the fixtures are too easy
to show what the reviewer adds.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from collections.abc import Sequence
from datetime import date
from pathlib import Path

from librarian.config import get_settings


def evals_dir() -> Path:
    return get_settings().review_dir / "evals"


def split_findings(report: str) -> list[str]:
    """The report's findings, one string each. Everything before the heading is ignored.

    The heading is FINDINGS, or ROWS for citation-checker, whose rows with `status: verified` are
    passes and so are not findings.
    """
    match = re.search(r"^(?:FINDINGS|ROWS)\b.*$", report, re.M)
    if not match:
        return []
    return [
        f
        for f in re.split(r"^\s*- (?=\w+:)", report[match.end() :], flags=re.M)[1:]
        if f.strip() and not re.search(r"^\s*status:\s*verified\b", f, re.M)
    ]


def score_case(case: dict, report: str) -> dict:
    findings = split_findings(report)
    caught, missed = [], []
    for fault in case["planted"]:
        phrases = [p.lower() for p in fault["any"]]
        hit = any(any(p in f.lower() for p in phrases) for f in findings)
        (caught if hit else missed).append(fault["id"])
    return {"case": case["id"], "findings": len(findings), "caught": caught, "missed": missed}


REPO_ROOT = Path(__file__).resolve().parents[4]


def reviewer_sha256(reviewer: str, agents_dir: Path | None = None) -> str | None:
    """sha256 of `.claude/agents/<reviewer>.md`, or None when the file is missing."""
    path = (agents_dir or REPO_ROOT / ".claude" / "agents") / f"{reviewer}.md"
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


BASELINE = "baseline"


def report_path(reports: Path, case_id: str, rep: int, arm: str = "") -> Path:
    """`<case id>.<rep>.txt`; a bare `<case id>.txt` stands in for rep 1.

    With `arm` the stem is `<case id>.<arm>`, so the baseline arm reads `<case id>.baseline.<rep>.txt`.
    """
    stem = f"{case_id}.{arm}" if arm else case_id
    path = reports / f"{stem}.{rep}.txt"
    bare = reports / f"{stem}.txt"
    return bare if rep == 1 and not path.exists() and bare.exists() else path


def score_reps(case: dict, reports: Sequence[str]) -> dict:
    """Score one case over several repeats. `caught` holds faults found in every repeat."""
    per_rep = [score_case(case, r) for r in reports]
    ids = [f["id"] for f in case["planted"]]
    caught = [i for i in ids if all(i in r["caught"] for r in per_rep)]
    missed = [i for i in ids if all(i in r["missed"] for r in per_rep)]
    unstable = [i for i in ids if i not in caught and i not in missed]
    return {
        "case": case["id"],
        "caught": caught,
        "missed": missed,
        "unstable": unstable,
        "caught_per_rep": [len(r["caught"]) for r in per_rep],
        "findings": max(r["findings"] for r in per_rep),
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="librarian courses review score-eval",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("reviewer")
    parser.add_argument("--reports", type=Path, required=True)
    parser.add_argument(
        "--cases",
        type=Path,
        default=None,
        help="cases.json (default: logs/review/evals/cases.json)",
    )
    parser.add_argument("--reps", type=int, default=2, help="repeats per case (default 2)")
    parser.add_argument("--model", default="unknown", help="model the reviewer ran on, recorded")
    parser.add_argument("--agents-dir", type=Path, default=None, help="default: .claude/agents")
    parser.add_argument("--record", action="store_true")
    parser.add_argument(
        "--baseline",
        action="store_true",
        help="also score <case id>.baseline.<rep>.txt, the same fixtures reviewed by one general prompt",
    )
    args = parser.parse_args(argv)
    if args.reps < 1:
        print("--reps must be at least 1", file=sys.stderr)
        return 1
    cases_file = args.cases or evals_dir() / "cases.json"
    if not cases_file.is_file():
        print(f"no cases file: {cases_file}", file=sys.stderr)
        return 1
    cases = [
        c
        for c in json.loads(cases_file.read_text(encoding="utf-8"))
        if c["reviewer"] == args.reviewer
    ]
    if not cases:
        print(f"no cases for {args.reviewer}", file=sys.stderr)
        return 1
    today = date.today().isoformat()
    for arm in ("", BASELINE) if args.baseline else ("",):
        paths = {
            c["id"]: [
                report_path(args.reports, c["id"], rep, arm) for rep in range(1, args.reps + 1)
            ]
            for c in cases
        }
        missing = [p for ps in paths.values() for p in ps if not p.exists()]
        if missing:
            for p in missing:
                print(f"missing report: {p}", file=sys.stderr)
            return 1
        label = f"{args.reviewer} ({BASELINE}, no reviewer)" if arm else args.reviewer
        results = []
        for case in cases:
            result = score_reps(case, [p.read_text(encoding="utf-8") for p in paths[case["id"]]])
            results.append(result)
            line = (
                f"{case['id']}: caught {len(result['caught'])} of {len(case['planted'])} in every rep, "
                f"{result['findings']} findings"
            )
            if result["unstable"]:
                line += f", unstable {', '.join(result['unstable'])}"
            if result["missed"]:
                line += f", missed {', '.join(result['missed'])}"
            print(f"[{BASELINE}] {line}" if arm else line)
        planted = sum(len(c["planted"]) for c in cases)
        caught = sum(len(r["caught"]) for r in results)
        unstable = [u for r in results for u in r["unstable"]]
        control = sum(
            r["findings"] for c, r in zip(cases, results, strict=True) if not c["planted"]
        )
        print(
            f"{label}: recall {caught}/{planted} over {args.reps} rep(s), "
            f"{len(unstable)} unstable, {control} findings on clean controls"
        )
        if not args.record:
            continue
        row = {
            "ts": today,
            "reviewer": args.reviewer,
            "arm": arm or "reviewer",
            "caught": caught,
            "planted": planted,
            "control_findings": control,
            "missed": [m for r in results for m in r["missed"]],
            "unstable": unstable,
            "reviewer_sha256": None if arm else reviewer_sha256(args.reviewer, args.agents_dir),
            "model": args.model,
            "reps": args.reps,
            "caught_per_rep": [
                sum(r["caught_per_rep"][i] for r in results) for i in range(args.reps)
            ],
        }
        out = evals_dir() / "results.jsonl"
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
        kept = evals_dir() / "reports" / today
        kept.mkdir(parents=True, exist_ok=True)
        for p in (p for ps in paths.values() for p in ps):
            shutil.copyfile(p, kept / p.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
