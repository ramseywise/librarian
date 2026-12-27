"""Offline tests for the wording-test harness. Run with: uv run test.py"""
from wording_test import RUNS, WORDINGS, Row, control_shows_failure, hits, run_lab, stub_model, table

assert hits("a... b\u2026 c") == 2 and hits("plain.") == 0

calls = []
def spy(system, user, run):
    calls.append((system, run))
    return "fine."
rows = run_lab(spy)
assert len(calls) == len(WORDINGS) * RUNS == 20, len(calls)
assert not control_shows_failure(rows), "a clean control must trigger the stop rule"

rows = run_lab(stub_model)
by = {r.wording: r for r in rows}
assert control_shows_failure(rows)
assert by["control (no guidance)"].runs_with_match == 5
assert by["prohibition"].runs_with_match == 2
assert by["recipe"].runs_with_match == 0 and by["recipe with reason"].runs_with_match == 0
assert by["recipe with reason"].distinct_outputs == 1
ctl, pro = by["control (no guidance)"], by["prohibition"]
assert (ctl.min_hits, ctl.max_hits, ctl.distinct_outputs) == (1, 3, 3)
assert (pro.min_hits, pro.max_hits, pro.distinct_outputs) == (0, 1, 2)
assert "| prohibition | 2 of 5 |" in table(rows)
print("ok")
