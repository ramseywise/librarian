"""The codemap golden set and the pure scoring in `evals.run_codemap_eval` (issue #293).

The index itself is never built here: that needs a pinned checkout and the embedding model.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from evals import run_codemap_eval as ev
from evals.review import SETS, review_counts


def hit(sid: str, path: str, start: int, end: int, repo: str = "librarian") -> ev.Hit:
    return {
        "symbol_id": sid,
        "name": sid,
        "repo_id": repo,
        "file_id": f"{repo}:{path}",
        "start_line": start,
        "end_line": end,
    }


CASE = {"id": "c", "expected": [{"rel_path": "a/b.py", "start_line": 10, "end_line": 20}]}


@pytest.mark.unit
def test_golden_file_loads_and_is_a_registered_set() -> None:
    golden = ev.load_golden()

    assert len(golden["cases"]) >= 40
    assert len(golden["pinned_commit"]) == 40
    assert SETS["codemap"] == ev.GOLDEN_FILE.name
    assert review_counts(ev.GOLDEN_FILE)["total"] == len(golden["cases"])
    assert {c["category"] for c in golden["cases"]} == {"exact", "partial"}


@pytest.mark.unit
@pytest.mark.parametrize(
    ("h", "expected"),
    [
        (hit("x", "a/b.py", 15, 30), True),  # overlaps
        (hit("x", "a/b.py", 20, 25), True),  # touches the last line
        (hit("x", "a/b.py", 21, 25), False),  # just past
        (hit("x", "a/b.py", 1, 9), False),  # just before
        (hit("x", "a/c.py", 10, 20), False),  # other file
        (hit("x", "a/b.py", 10, 20, repo="other"), False),  # other repo
    ],
)
def test_is_hit_needs_path_and_line_overlap(h: ev.Hit, expected: bool) -> None:
    assert ev.is_hit(h, CASE, "librarian") is expected


@pytest.mark.unit
def test_rrf_rewards_agreement_over_one_list_s_first_place() -> None:
    a, b, c = (hit(s, "f.py", 1, 2) for s in "abc")

    fused = ev.rrf([[a, b], [c, b]])

    assert [h["symbol_id"] for h in fused] == ["b", "a", "c"]  # b is second twice; a, c once first


@pytest.mark.unit
def test_summarise_counts_misses_in_both_rates() -> None:
    results = [
        {"category": "x", "first_hit_rank": {"name": 1, "semantic": None, "fused": 2}},
        {"category": "x", "first_hit_rank": {"name": None, "semantic": None, "fused": 4}},
    ]

    s = ev.summarise(results)

    assert s["name"] == {"hit_rate": 0.5, "mean_reciprocal_rank": 0.5}
    assert s["semantic"] == {"hit_rate": 0.0, "mean_reciprocal_rank": 0.0}
    assert s["fused"] == {"hit_rate": 1.0, "mean_reciprocal_rank": 0.375}


@pytest.mark.unit
def test_load_golden_rejects_a_bad_range(tmp_path: Path) -> None:
    f = tmp_path / "g.json"
    f.write_text(
        '{"pinned_commit": "x", "repo": "r", "cases": [{"id": "1", "name": "n", "query": "q",'
        ' "expected": [{"rel_path": "p", "start_line": 9, "end_line": 3}]}]}'
    )

    with pytest.raises(ValueError, match="bad line range"):
        ev.load_golden(f)
