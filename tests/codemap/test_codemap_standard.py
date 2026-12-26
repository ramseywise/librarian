"""The engineering-standard generator: manifest checks and how a status is counted."""

from __future__ import annotations

from typing import Any

from librarian.tools.codemap import standard


def _practice(**over: Any) -> dict[str, Any]:  # noqa: ANN401 - test fixture overrides
    base = {
        "id": "F1",
        "group": "F",
        "short": "failure shown",
        "requirement": "A failure is never an ordinary answer",
        "applies": {"kind": "U"},
        "stages": ["deliver"],
        "check": "handlers",
        "verification": ["automated"],
        "required_for_yes": ["automated"],
        "evidence_required": "test",
        "severity": "blocking",
        "dependencies": [],
        "references": [],
        "course_mapping": "none",
        "backlog": "none",
        "change_history": [],
    }
    return base | over


def _manifest(*practices: dict[str, Any]) -> dict[str, Any]:
    return {
        "version": 4,
        "repos": ["demo"],
        "groups": [{"id": "F", "title": "Honest failure"}],
        "practices": list(practices),
    }


def _row(**over: Any) -> dict[str, Any]:  # noqa: ANN401 - test fixture overrides
    return {"id": "F1", "status": "yes", "evidence": "test", "version": 4} | over


def test_a_valid_manifest_has_no_errors() -> None:
    assessments = {"demo": {"repo": "demo", "rows": [_row()]}}
    assert standard.check(_manifest(_practice()), assessments) == []


def test_check_reports_bad_enums_and_missing_dependencies() -> None:
    bad = _practice(severity="urgent", dependencies=["Z9"], required_for_yes=["review"])
    errors = standard.check(
        _manifest(bad), {"demo": {"repo": "demo", "rows": [_row(status="maybe")]}}
    )
    joined = "\n".join(errors)
    assert "severity urgent" in joined
    assert "dependency Z9" in joined
    assert "required_for_yes review" in joined
    assert "status maybe" in joined


def test_a_conditional_row_needs_its_condition() -> None:
    errors = standard.check(_manifest(_practice(applies={"kind": "C"})), {})
    assert any("applies.when" in e for e in errors)


def test_yes_with_enough_evidence_counts() -> None:
    assert standard.cell(_practice(), _row()) == ("Y", "yes")


def test_yes_below_the_required_evidence_is_not_counted_as_met() -> None:
    assert standard.cell(_practice(), _row(evidence="code")) == ("Y~", "short")
    assert standard.cell(_practice(), _row(evidence=None)) == ("Y~", "short")


def test_an_assessment_older_than_the_wording_is_marked() -> None:
    changed = _practice(change_history=[{"version": 4, "change": "wording revised"}])
    assert standard.cell(changed, _row(version=3)) == ("Y*", "yes")


def test_not_applicable_and_unassessed_rows_are_not_counted() -> None:
    assert standard.cell(_practice(), _row(status="n/a")) == ("-", "skip")
    assert standard.cell(_practice(), None) == ("?", "skip")


def test_a_reference_does_not_count_as_an_assessment() -> None:
    practice = _practice(references=["ours: demo `handlers.py`"])
    page = standard.render_parity(
        _manifest(practice), {"demo": {"repo": "demo", "rows": []}}, "# Parity", ""
    )
    assert "| F1 | failure shown | b | ? |" in page
