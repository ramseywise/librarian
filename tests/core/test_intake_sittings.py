"""`courses review intake-sittings`: completed sittings re-run against cut-offs, from the DB."""

from __future__ import annotations

import json
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

import pytest
from sqlalchemy import Engine, create_engine, insert

from librarian import accounts
from librarian.courses.placement import Cuts
from librarian.courses.review import intake_sittings as sittings
from librarian.db import tables
from librarian.db.migrate import upgrade

CUTS = Cuts(block_size=4, pass_share=0.75, fail_share=0.25)


@pytest.fixture()
def engine(tmp_path: Path) -> Iterator[Engine]:
    eng = create_engine(f"sqlite:///{tmp_path / 'u.db'}")
    upgrade(eng)
    accounts.add_user(eng, "a@example.com")
    yield eng
    eng.dispose()


def _sit(
    eng: Engine, sid: str, first_right: int, second: tuple[str, int] | None, stored: str
) -> None:
    now = datetime.now(UTC)
    profile = {
        "role": "analyst",
        "goal": "do-the-work",
        "subjects": ["ds"],
        "untested": [],
        "experience": {"ds": "use-at-work"},
    }
    blocks = [(1, "core", first_right)] + ([(2, *second)] if second else [])
    with eng.begin() as conn:
        uid = conn.execute(tables.users.select()).first().id
        conn.execute(
            insert(tables.intakes).values(
                id=sid, user_id=uid, started_at=now, completed_at=now, profile=json.dumps(profile)
            )
        )
        for block, depth, right in blocks:
            for i in range(4):
                conn.execute(
                    insert(tables.intake_responses).values(
                        intake_id=sid,
                        subject="ds",
                        question_key=f"placement:{sid}-{block}-{i}",
                        depth=depth,
                        block=block,
                        result="right" if i < right else "wrong",
                    )
                )
        conn.execute(
            insert(tables.placements).values(
                user_id=uid,
                subject="ds",
                suggested_tier=stored,
                chosen_tier=stored,
                source="test",
                intake_id=sid,
                updated_at=now,
            )
        )


def _run(eng: Engine, cuts: Cuts = CUTS) -> tuple[list[sittings.Line], str]:
    rows = sittings.lines(*sittings.load(eng), cuts)
    return rows, sittings.render(rows, cuts)


def test_a_sitting_is_scored_per_block_and_matches_the_stored_tier(engine: Engine) -> None:
    _sit(engine, "s1" + "0" * 30, 4, ("deep", 4), "specialist")
    rows, text = _run(engine)
    assert [(r.tier, r.stored) for r in rows] == [("specialist", "specialist")]
    assert "core 4/4 pass" in text and "deep 4/4 pass" in text
    assert "would change" in text and "0 tested" in text


def test_other_cut_offs_show_which_tiers_would_move(engine: Engine) -> None:
    # 3/4 is a pass at 0.75 but the middle band at 0.80.
    _sit(engine, "s2" + "0" * 30, 3, ("deep", 3), "practitioner")
    assert _run(engine)[0][0].tier == "specialist"  # 3/4 passes at 0.75, and so does deep
    strict = Cuts(4, 0.80, 0.25)
    rows, text = _run(engine, strict)
    assert rows[0].tier == "practitioner"  # middle band: practitioner, whatever deep did
    assert "mid" in text


def test_the_stored_tier_that_disagrees_is_flagged(engine: Engine) -> None:
    _sit(engine, "s3" + "0" * 30, 4, ("deep", 4), "practitioner")
    _, text = _run(engine)
    assert " *" in text and "1 tested subject(s) would change" in text


def test_no_sitting_and_no_user_data_in_the_output(engine: Engine) -> None:
    assert _run(engine)[1] == "no completed sittings"
    _sit(engine, "s4" + "0" * 30, 0, None, "foundations")
    text = _run(engine)[1]
    assert "a@example.com" not in text
    assert text.count("s4000000") == 1
