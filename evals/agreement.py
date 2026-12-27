"""Agreement between the LLM judge and human scores (issue #215).

Pure calculation, no model call. Inputs are two equal-length score lists (one number per rubric
line, 0 to 1 in the chat eval); pairs where either side is None are skipped.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

# Scores are 0 / 0.5 / 1, so "within one point" means one step on that scale.
DEFAULT_ONE_POINT = 0.5


def _pairs(
    judge: Sequence[float | None], human: Sequence[float | None]
) -> list[tuple[float, float]]:
    if len(judge) != len(human):
        raise ValueError(f"length mismatch: {len(judge)} judge scores, {len(human)} human scores")
    return [(j, h) for j, h in zip(judge, human, strict=True) if j is not None and h is not None]


def _ranks(xs: Sequence[float]) -> list[float]:
    """Average ranks (1-based), ties share the mean of their positions."""
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    ranks = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return ranks


def spearman(a: Sequence[float], b: Sequence[float]) -> float | None:
    """Spearman rank correlation (Pearson on average ranks); None when undefined.

    Undefined: fewer than two pairs, or one side constant (no variance in its ranks).
    """
    if len(a) != len(b):
        raise ValueError("length mismatch")
    if len(a) < 2:
        return None
    ra, rb = _ranks(a), _ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb, strict=True))
    va = sum((x - ma) ** 2 for x in ra)
    vb = sum((y - mb) ** 2 for y in rb)
    if va == 0 or vb == 0:
        return None
    return cov / math.sqrt(va * vb)


def agreement_stats(
    judge: Sequence[float | None],
    human: Sequence[float | None],
    *,
    within: float = DEFAULT_ONE_POINT,
) -> dict[str, Any]:
    """Exact agreement, within-one-point agreement and Spearman rho between two score lists.

    `within` is the largest gap that still counts as within one point (0.5 on the chat rubric's
    0 / 0.5 / 1 scale; pass 1 for a 1-5 scale). Empty input gives n = 0 and None for each stat.
    """
    pairs = _pairs(judge, human)
    n = len(pairs)
    if not n:
        return {"n": 0, "exact": None, "within_one": None, "spearman": None}
    exact = sum(abs(j - h) < 1e-9 for j, h in pairs) / n
    near = sum(abs(j - h) <= within + 1e-9 for j, h in pairs) / n
    return {
        "n": n,
        "exact": exact,
        "within_one": near,
        "spearman": spearman([j for j, _ in pairs], [h for _, h in pairs]),
    }
