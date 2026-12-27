"""Which session and hook rows no person's work produced (#269).

Rules copied from guacamayo's `src/telemetry/automated.py` (#206); keep the patterns
identical so both repos' totals stay explainable. The store keeps every row and marks the
automated ones in `sessions.automated_kind` (NULL for a real session); readers leave the
marked rows out.
"""

from __future__ import annotations

import re
from typing import Any

REVIEW = "review driver"
SWEEP = "sweep"
EVAL = "eval"
TEMP = "in a temp directory"
KINDS = (REVIEW, SWEEP, EVAL, TEMP)

REVIEW_SURFACE = "sdk-py-review"
"""The entrypoint the review driver gives its sessions. Stored as `surface`.

Sessions from before the driver set it (2026-12-26) are known only by their path.
"""

_TEMP_PATH = r"(?:/private)?/(?:var/folders|tmp)(?=/|$)"
# Checked in order, so a review inside a sweep checkout is a sweep, and a review in a temp
# checkout is a review.
_PATHS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (REVIEW, re.compile(rf"^{_TEMP_PATH}.*/review-[^/]+/project(?:/|$)")),
    (SWEEP, re.compile(r"/\.sounding/sweeps/checkouts(?:/|$)")),
    (EVAL, re.compile(r"/evals/review/cases(?:/|$)")),
)
_TEMP = re.compile(rf"^{_TEMP_PATH}")

# A guard logs the path it judged: alone after its verdict, or as `target=`. A temp path
# anywhere else is part of a real command, and that row is kept.
_FIXTURE_CONTEXT = re.compile(rf"^(?:(?:pass|reject|warn):\s*)?{_TEMP_PATH}|\btarget={_TEMP_PATH}")


def automated_kind(row: dict[str, Any]) -> str | None:
    """Which kind of automated run a session is, or None for a session to count.

    Reads a store row (`project`, `surface`) or a parsed session (`project_path`,
    `entrypoint`). Unattended CLI runs in a repo are counted.
    """
    project = str(row.get("project") or row.get("project_path") or "")
    for kind, pattern in _PATHS:
        if pattern.search(project):
            return kind
    if (row.get("surface") or row.get("entrypoint")) == REVIEW_SURFACE:
        return REVIEW
    return TEMP if _TEMP.match(project) else None


def exclude_automated(sessions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The parsed sessions a person worked in."""
    return [s for s in sessions if automated_kind(s) is None]


def is_fixture_hook_row(row: dict[str, Any]) -> bool:
    """True when a hook-log row came from a hook test, not from a session."""
    return row.get("repo") == "tmp" or bool(_FIXTURE_CONTEXT.search(str(row.get("context") or "")))
