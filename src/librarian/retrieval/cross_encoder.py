"""Cross-encoder reranking: the second ranking stage, `cross-encoder-blend` by default.

The default ranking scores a query and a page apart (BM25, and the cosine of two vectors made
separately). A cross-encoder reads the query and the page text together, which is slower and
usually sharper at the top of the list. Here it reorders the candidates the blend has already
scored; it never adds one.

The blend became the default on 2026-12-25 after clearing `make eval-gate` on all six arms
(numbers in docs/status.md). `LIBRARIAN_RERANKER=none` switches it off; `cross-encoder` (the
model's order alone) failed the sem and graph floors and stays an experiment, selectable through
`LIBRARIAN_RERANKER` or `LIBRARIAN_EXPERIMENT`. The model is in the image and the API warmup;
elsewhere the first search loads it. If it cannot be loaded, searches keep the first-stage
order and report `reranker_unavailable`.
"""

from __future__ import annotations

import math
import re
import threading
from typing import TYPE_CHECKING

from librarian.config import get_settings
from librarian.log_config import get_logger
from librarian.retrieval import embeddings

if TYPE_CHECKING:
    from sentence_transformers import CrossEncoder

log = get_logger(__name__)

# cross-encoder: order by the cross-encoder alone.
# cross-encoder-blend: the mean of the blended score and the cross-encoder's, each scaled to
# 0..1 over the candidates, so a page the first stage is sure of is not thrown far down by one
# model's reading of its opening lines.
CROSS_ENCODER_EXPERIMENT = "cross-encoder"
CROSS_ENCODER_BLEND_EXPERIMENT = "cross-encoder-blend"

MODEL_NAME = get_settings().cross_encoder_model
# What the model reads of a page: title, summary and the start of the body. The model's own
# limit is 512 tokens for query and passage together, so more text than this is cut anyway.
PASSAGE_CHARS = 1200
# How many of the first stage's candidates the model reads, best first; the rest are dropped
# (a search never returns fewer than its limit for this). 0 = all of them.
CANDIDATES = get_settings().reranker_candidates

_FRONTMATTER_RE = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)

_model: CrossEncoder | None = None
_model_lock = threading.Lock()
# Why the model could not be loaded, or ''. Set once; searches then keep the first-stage order
# and report `reranker_unavailable`.
LOAD_ERROR = ""


def mode(variant: str) -> str:
    """The reranker in force: one named in the experiment `variant`, else the configured one.

    '' means none: `LIBRARIAN_RERANKER=none`, or a setting that names no known reranker.
    """
    for name in (CROSS_ENCODER_BLEND_EXPERIMENT, CROSS_ENCODER_EXPERIMENT):
        if name in variant:
            return name
    configured = get_settings().reranker.strip().lower()
    return (
        configured
        if configured in (CROSS_ENCODER_BLEND_EXPERIMENT, CROSS_ENCODER_EXPERIMENT)
        else ""
    )


def get_model() -> CrossEncoder:
    """The loaded model. A failed load is remembered and not tried again in this process:
    a host with no route to the model would otherwise wait on a download for every search."""
    global _model, LOAD_ERROR
    if _model is None:
        with _model_lock:
            if _model is None:
                if LOAD_ERROR:
                    raise RuntimeError(LOAD_ERROR)
                from sentence_transformers import CrossEncoder

                try:
                    # The copy on disk first (the image ships one): loading by name asks the
                    # hub for the file list, which took 69 s to give up with no network.
                    try:
                        _model = CrossEncoder(MODEL_NAME, local_files_only=True)
                    except Exception:
                        _model = CrossEncoder(MODEL_NAME)
                except Exception as exc:
                    LOAD_ERROR = f"{type(exc).__name__}: {exc}"
                    raise
    return _model


def warmup() -> None:
    """Load the model now if a reranker is configured. A failure is recorded, not raised."""
    if not embeddings.HAS_EMBEDDINGS or not mode(""):
        return
    try:
        scores("warmup", ["warmup"])
    except Exception as exc:
        log.error("cross_encoder.warmup.failed", error=str(exc))


def passage(title: str, summary: str, content: str) -> str:
    body = _FRONTMATTER_RE.sub("", content or "", count=1).strip()
    return f"{title}. {summary}\n\n{body}"[:PASSAGE_CHARS]


def scores(query: str, passages: list[str]) -> list[float]:
    """One relevance logit per passage (higher is better). Raises if the model cannot run."""
    # The same lock as `embeddings.encode`: both models run on torch, and concurrent use is the
    # suspect in a segfault seen there on Apple silicon.
    model = get_model()  # loaded outside the lock: a slow first load must not stall encoding
    with embeddings._encode_lock:
        out = model.predict([(query, p) for p in passages])
    return [float(s) for s in out]


def _unit(values: list[float]) -> list[float]:
    lo, hi = min(values), max(values)
    if hi - lo < 1e-12:
        return [1.0] * len(values)
    return [(v - lo) / (hi - lo) for v in values]


def reorder(
    query: str,
    ranked: list[tuple],
    limit: int,
    variant: str,
    failures: list[str] | None = None,
) -> list[tuple]:
    """`ranked` (7-tuples, best first, score last) reordered under `variant`, cut to `limit`.

    A failure leaves the blended order in place and is logged: the reranker must never cost
    a search its results. The error's type is appended to `failures`, so the caller can report
    the result as degraded and keep it out of the query cache.
    """
    if CANDIDATES > 0:
        ranked = ranked[: max(limit, CANDIDATES)]
    if len(ranked) < 2:
        return ranked[:limit]
    try:
        logits = scores(query, [passage(r[1], r[3], r[4]) for r in ranked])
    except Exception as e:
        log.warning("cross_encoder_failed", error=str(e), error_type=type(e).__name__)
        if failures is not None:
            failures.append(type(e).__name__)
        return ranked[:limit]
    relevance = [1.0 / (1.0 + math.exp(-x)) for x in logits]
    if variant != CROSS_ENCODER_BLEND_EXPERIMENT:
        order = sorted(range(len(ranked)), key=lambda i: (relevance[i], -i), reverse=True)
        return [(*ranked[i][:6], relevance[i]) for i in order[:limit]]
    first = [float(r[6]) for r in ranked]
    scaled = [(a + b) / 2 for a, b in zip(_unit(first), _unit(logits), strict=True)]
    order = sorted(range(len(ranked)), key=lambda i: (scaled[i], -i), reverse=True)
    # The scaled mean sets the order but always puts the best candidate near 1.0, even for a
    # query the corpus cannot answer. The score reported is absolute instead: the mean of the
    # first-stage score and the model's relevance, never rising down the list.
    out, ceiling = [], 1.0
    for i in order[:limit]:
        ceiling = min(ceiling, (first[i] + relevance[i]) / 2)
        out.append((*ranked[i][:6], ceiling))
    return out
