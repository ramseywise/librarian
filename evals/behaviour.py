"""Correct abstention: does what the agent did match `expected_behaviour` (issue #215)?

The eval reports three scores apart, so one cannot hide another:

    correctness          the answer is right (chat: rubric score; grounding: expected page cited)
    grounding            citations are to pages the run read (and, in grounding, claims supported)
    correct abstention   the observed behaviour equals `expected_behaviour`, where a case sets it

Observed behaviour is read from the run, not judged by a model:

    refuse    the loop ended in its refusal notice
    abstain   the run cited no page (the same test as the `abstention` / `no_answer_clean` rates)
    answer    the run cited at least one page
    ask       not observable without reading the text: such a case is counted as unscorable
    retry     the agent fixes its own call and says nothing: not observable either, unscorable

A case with no `expected_behaviour` is left out. A machine-proposed expectation scores the same
as a reviewed one here; the report says how many scored cases carry a human review.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any


def observe_behaviour(*, refused: bool, cited: Sequence[str]) -> str:
    """refuse, abstain or answer, from a run's refusal notice and citations."""
    if refused:
        return "refuse"
    return "answer" if cited else "abstain"


@dataclass(frozen=True)
class BehaviourCheck:
    expected: str | None
    observed: str | None
    reviewed: bool = False


def behaviour_summary(checks: Sequence[BehaviourCheck]) -> dict[str, Any]:
    """correct_abstention over the checks that set an expectation and can be observed."""
    with_expectation = [c for c in checks if c.expected is not None]
    scorable = [
        c for c in with_expectation if c.expected not in ("ask", "retry") and c.observed is not None
    ]
    correct = [c for c in scorable if c.observed == c.expected]
    return {
        "correct_abstention": len(correct) / len(scorable) if scorable else None,
        "n_behaviour_scored": len(scorable),
        "n_behaviour_reviewed": sum(c.reviewed for c in scorable),
        "n_behaviour_unscorable": len(with_expectation) - len(scorable),
    }
