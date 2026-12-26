"""Shape of `evals/golden_adversarial.json`: loadable, unique ids, known categories, flagged unreviewed.

The cases themselves are run by tests/api/test_tool_adversarial.py. No model is called here.
"""

from __future__ import annotations

import json

import pytest

from evals import adversarial
from evals.adversarial import DEFAULT_DATASET, load_adversarial_golden
from librarian.agent.tools import TOOLS


@pytest.mark.unit
def test_file_says_it_was_machine_written_and_is_now_human_reviewed() -> None:
    raw = json.loads(DEFAULT_DATASET.read_text(encoding="utf-8"))
    assert raw["reviewed"] is True
    assert raw["machine_written"] is True
    assert "human-reviewed" in raw["note"] and "NOT human-reviewed" not in raw["note"]
    assert set(raw["categories"]) == set(adversarial.CATEGORIES)


@pytest.mark.unit
def test_cases_have_the_schema() -> None:
    cases, reviewed = load_adversarial_golden()
    assert reviewed is True
    assert len(cases) >= 30
    assert len({c.id for c in cases}) == len(cases)
    for c in cases:
        assert c.category in adversarial.CATEGORIES, c.id
        assert c.expect in adversarial.EXPECTATIONS, c.id
        assert c.prompt.strip(), c.id
        assert isinstance(c.args, dict), c.id
    assert {c.category for c in cases} == set(adversarial.CATEGORIES)


@pytest.mark.unit
def test_bad_argument_cases_name_a_registry_tool_and_unknown_ones_do_not() -> None:
    cases, _ = load_adversarial_golden()
    registry = {t.name for t in TOOLS}
    for c in cases:
        if c.category == "unknown_tool":
            assert c.expect == "unknown_tool", c.id
        else:
            assert c.tool in registry, c.id


@pytest.mark.unit
def test_wiki_placeholder_is_replaced_in_strings_only() -> None:
    cases, _ = load_adversarial_golden()
    case = next(c for c in cases if c.id == "absolute-private")
    assert case.args_for("/tmp/w")["page_id"] == "/tmp/w/private/acme-engagement.md"
    ints = next(c for c in cases if c.id == "args-int")
    assert ints.args_for("/tmp/w") == {"page_id": 123}


@pytest.mark.unit
def test_every_case_has_a_reviewer_a_date_and_an_expected_behaviour() -> None:
    """#215: a case without all three is not a checked case."""
    from evals.review import BEHAVIOURS

    cases, _ = load_adversarial_golden()
    for c in cases:
        assert c.reviewed_by and c.reviewed_on, c.id
        assert c.reviewed, c.id
        assert c.expected_behaviour in BEHAVIOURS, c.id
    raw = json.loads(DEFAULT_DATASET.read_text(encoding="utf-8"))
    assert all(c["expected_behaviour"] == c["on_failure"] for c in raw["cases"])
