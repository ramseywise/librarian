"""Shared run control for the paid eval runners: trials and the consecutive-failure stop rule.

Kept apart from the runners because `run_grounding_eval` imports `run_chat_eval`; both import this
and it imports neither.

    trials              each question runs N times (trial index 0..N-1). Neither runner has a
                        response cache today; the trial index is recorded on every result, and any
                        cache added later must put it in its key or trials 2..N would be replays.
    stop rule           K provider failures in a row (a result with `errored` set) end the run: an
                        outage would otherwise burn the whole budget on empty answers. Questions
                        not reached are absent from the results, so they are never scored.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

DEFAULT_MAX_CONSECUTIVE_FAILURES = 3


class _HasErrored(Protocol):
    id: str
    errored: bool


@dataclass
class FailureStreak:
    """Counts provider failures in a row. `max_consecutive` of 0 turns the rule off."""

    max_consecutive: int = DEFAULT_MAX_CONSECUTIVE_FAILURES
    streak: int = 0

    def record(self, errored: bool) -> bool:
        """Note one outcome; True when the run should stop now."""
        self.streak = self.streak + 1 if errored else 0
        return 0 < self.max_consecutive <= self.streak

    def reason(self) -> str:
        return (
            f"stopped after {self.streak} provider failures in a row "
            f"(--max-consecutive-failures {self.max_consecutive}); "
            "the remaining questions were not run and are not scored."
        )


def per_question_means(
    results: list[_HasErrored], value: dict[str, list[float | None]]
) -> dict[str, dict[str, float | int | None]]:
    """Per question id across trials: `trials` (non-errored runs) and the mean of each metric.

    `value` maps a metric name to one number per result, aligned with `results` (None = not
    measured). Errored runs are left out of both the count and the means.
    """
    out: dict[str, dict[str, float | int | None]] = {}
    ids = list(dict.fromkeys(r.id for r in results))
    for qid in ids:
        idx = [i for i, r in enumerate(results) if r.id == qid and not r.errored]
        row: dict[str, float | int | None] = {"trials": len(idx)}
        for name, nums in value.items():
            vals = [v for i in idx if (v := nums[i]) is not None]
            row[name] = sum(vals) / len(vals) if vals else None
        out[qid] = row
    return out
