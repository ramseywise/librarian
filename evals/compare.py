"""Compare two eval baselines: which golden cases were gained, lost or missed by both.

Usage: python -m evals.compare --baseline <file> --candidate <file>

Exit codes: 0 compared (report only, lost ids do not fail the run yet), 2 the two runs are
not comparable (different golden set hash, embedding model or entry count, or a file with
no per-case ranks). A failing rule for lost ids waits until we have counted how many ids
flip between two clean runs (#292).
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

# Provenance fields that must match before two runs say anything about each other.
COMPARABLE_KEYS = ("golden_set_hash", "embedding_model_id", "n_entries")

EXIT_NOT_COMPARABLE = 2


@dataclass
class Comparison:
    gained: list[str] = field(default_factory=list)
    lost: list[str] = field(default_factory=list)
    shared_miss: list[str] = field(default_factory=list)
    mismatches: list[str] = field(default_factory=list)

    @property
    def comparable(self) -> bool:
        return not self.mismatches


def compare(baseline: dict, candidate: dict) -> Comparison:
    """Diff two baseline payloads by case id. Never raises on a mismatch: it reports it."""
    out = Comparison()
    for key in COMPARABLE_KEYS:
        if baseline.get(key) != candidate.get(key):
            out.mismatches.append(f"{key}: {baseline.get(key)!r} != {candidate.get(key)!r}")
    for label, payload in (("baseline", baseline), ("candidate", candidate)):
        if not isinstance(payload.get("cases"), dict):
            out.mismatches.append(f"{label} has no per-case ranks (`cases`)")
    if out.mismatches:
        return out
    base, cand = baseline["cases"], candidate["cases"]
    for case_id in sorted(set(base) | set(cand)):
        was = bool(base.get(case_id, {}).get("hit"))
        now = bool(cand.get(case_id, {}).get("hit"))
        if now and not was:
            out.gained.append(case_id)
        elif was and not now:
            out.lost.append(case_id)
        elif not was and not now:
            out.shared_miss.append(case_id)
    return out


def format_comparison(result: Comparison, arm: str = "") -> str:
    head = f"arm {arm}: " if arm else ""
    if not result.comparable:
        return "\n".join([f"{head}NOT COMPARABLE", *(f"  {m}" for m in result.mismatches)])
    return "\n".join(
        [
            f"{head}gained {len(result.gained)}, lost {len(result.lost)}, "
            f"shared misses {len(result.shared_miss)}",
            f"  lost: {', '.join(result.lost) or '-'}",
            f"  gained: {', '.join(result.gained) or '-'}",
            f"  shared misses: {', '.join(result.shared_miss) or '-'}",
        ]
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare two eval baseline files.")
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args(argv)
    baseline = json.loads(args.baseline.read_text())
    candidate = json.loads(args.candidate.read_text())
    result = compare(baseline, candidate)
    print(format_comparison(result, arm=str(candidate.get("arm") or "")))
    return 0 if result.comparable else EXIT_NOT_COMPARABLE


if __name__ == "__main__":
    sys.exit(main())
