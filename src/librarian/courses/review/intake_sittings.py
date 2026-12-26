"""Completed intake sittings against the cut-offs, for calibrating them (free: reads the local DB).

    librarian courses review intake-sittings [--pass-share 0.75] [--fail-share 0.25]

One line per subject of each completed sitting: the self-rating, the block 1 score and its band,
the block 2 scores, the tier the rule gives now and the tier that was stored. `--pass-share` and
`--fail-share` re-run the same rule with other cut-offs (nothing is written, and
the configured cut-offs are not changed); a `*` marks a subject whose tier would change. Ends with
the tier counts and how many sittings the data holds. Sittings are shown by the first eight
characters of their id, with role and goal; user ids, emails and free text are never printed.
The stored tier is the learner's latest placement only, so an older sitting of a retaker shows `?`. Subjects placed from the goal (skipped or too thin to test) have no answers and are counted apart.
Needs `DATABASE_URL`; exit 0 with "no completed sittings" when the database holds none.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, replace
from typing import Any

from sqlalchemy import Engine, select

from librarian.config import get_settings
from librarian.courses import placement
from librarian.courses.placement import Cuts, Score
from librarian.db import get_engine, tables


@dataclass(frozen=True)
class Line:
    sitting: str
    role: str
    goal: str
    subject: str
    rating: str
    first: Score | None
    second: tuple[Score, ...]
    stored: str
    tier: str
    borderline_with: str | None


def scores(rows: Sequence[Any], block: int) -> list[Score]:
    """Right answers out of those asked, per depth, for one block. An unanswered row is not right."""
    by_depth: dict[str, list[Any]] = {}
    for row in rows:
        if row.block == block:
            by_depth.setdefault(row.depth, []).append(row)
    return [
        Score(d, sum(r.result == placement.RIGHT for r in g), len(g)) for d, g in by_depth.items()
    ]


def lines(
    sittings: Sequence[Any],
    answers: dict[str, list[Any]],
    stored: dict[tuple[str, str], str],
    cuts: Cuts,
) -> list[Line]:
    """Every subject of every sitting, re-run through the rule with `cuts`."""
    out: list[Line] = []
    for s in sittings:
        profile = json.loads(s.profile)
        rows = answers.get(s.id, [])
        for subject in profile["subjects"]:
            mine = [r for r in rows if r.subject == subject]
            first = scores(mine, 1)
            second = tuple(scores(mine, 2))
            suggestion = placement.suggest(first[0], second, cuts) if first else None
            out.append(
                Line(
                    s.id[:8],
                    profile.get("role", "?"),
                    profile.get("goal", "?"),
                    subject,
                    profile.get("experience", {}).get(subject, "?"),
                    first[0] if first else None,
                    second,
                    stored.get((s.id, subject), "?"),
                    suggestion.tier if suggestion else placement.from_goal(profile["goal"]).tier,
                    suggestion.borderline_with if suggestion else None,
                )
            )
    return out


def _fmt(score: Score | None, cuts: Cuts) -> str:
    if score is None:
        return "-"
    share = score.right / score.asked if score.asked else 0.0
    band = "pass" if share >= cuts.pass_share else "fail" if share <= cuts.fail_share else "mid"
    return f"{score.depth} {score.right}/{score.asked} {band}"


def render(rows: Sequence[Line], cuts: Cuts) -> str:
    """The sheet: one line per subject, then the totals."""
    if not rows:
        return "no completed sittings"
    out = [
        f"cut-offs: pass >= {cuts.pass_share:.2f}, fail <= {cuts.fail_share:.2f}, "
        f"block of {cuts.block_size}",
        "sitting  role / goal                 subject          rating       block 1          "
        "block 2                      tier now          stored",
    ]
    for r in rows:
        later = ", ".join(_fmt(s, cuts) for s in r.second) or "-"
        tier = r.tier + (f" (or {r.borderline_with})" if r.borderline_with else "")
        flag = " *" if r.first and r.stored != "?" and r.tier != r.stored else ""
        out.append(
            f"{r.sitting:<8} {r.role + ' / ' + r.goal:<26} {r.subject:<16} {r.rating:<12} "
            f"{_fmt(r.first, cuts):<16} {later:<28} {tier:<17} {r.stored}{flag}"
        )
    tested = [r for r in rows if r.first]
    out.append("")
    out.append(
        f"{len({r.sitting for r in rows})} sitting(s), {len(tested)} tested subjects, "
        f"{len(rows) - len(tested)} placed from the goal"
    )
    out.append(
        "tier now: " + ", ".join(f"{t} {n}" for t, n in Counter(r.tier for r in tested).items())
    )
    changed = sum(r.stored != "?" and r.tier != r.stored for r in tested)
    out.append(f"{changed} tested subject(s) would change from the stored tier (marked *)")
    return "\n".join(out)


def load(
    engine: Engine | None = None,
) -> tuple[list[Any], dict[str, list[Any]], dict[tuple[str, str], str]]:
    """Completed sittings, their answers by sitting, and the stored suggested tier per (sitting, subject)."""
    t, r, p = tables.intakes, tables.intake_responses, tables.placements
    with (engine or get_engine()).connect() as conn:
        sittings = list(
            conn.execute(
                select(t).where(t.c.completed_at.is_not(None)).order_by(t.c.started_at)
            ).all()
        )
        ids = [s.id for s in sittings]
        answers: dict[str, list[Any]] = {i: [] for i in ids}
        for row in conn.execute(select(r).where(r.c.intake_id.in_(ids)).order_by(r.c.id)):
            answers[row.intake_id].append(row)
        stored = {
            (row.intake_id, row.subject): row.suggested_tier
            for row in conn.execute(select(p).where(p.c.intake_id.in_(ids)))
        }
    return sittings, answers, stored


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="librarian courses review intake-sittings",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--pass-share", type=float)
    parser.add_argument("--fail-share", type=float)
    args = parser.parse_args(argv)
    cuts = Cuts.of(get_settings())
    cuts = replace(
        cuts,
        pass_share=args.pass_share if args.pass_share is not None else cuts.pass_share,
        fail_share=args.fail_share if args.fail_share is not None else cuts.fail_share,
    )
    if cuts.fail_share >= cuts.pass_share:
        parser.error("--fail-share must be below --pass-share")
    sittings, answers, stored = load()
    print(render(lines(sittings, answers, stored, cuts), cuts))
    return 0
