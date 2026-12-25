"""Cross-encoder reranking: the `cross-encoder*` experiments, off by default.

The default ranking scores a query and a page apart (BM25, and the cosine of two vectors made
separately). A cross-encoder reads the query and the page text together, which is slower and
usually sharper at the top of the list. Here it reorders the candidates the blend has already
scored; it never adds one.

Opt-in through `LIBRARIAN_EXPERIMENT`, like the `section-*` and `hybrid-union` experiments, and
like them it stays off until it clears `make eval-gate` on all six arms. The model is not part of
the image or the warmup: the first search under the experiment downloads and loads it.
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

_FRONTMATTER_RE = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)

_model: CrossEncoder | None = None
_model_lock = threading.Lock()


def mode(variant: str) -> str:
    """The `cross-encoder*` experiment named in `variant`, or ''."""
    for name in (CROSS_ENCODER_BLEND_EXPERIMENT, CROSS_ENCODER_EXPERIMENT):
        if name in variant:
            return name
    return ""


def get_model() -> CrossEncoder:
    global _model
    if _model is None:
        with _model_lock:
            if _model is None:
                from sentence_transformers import CrossEncoder

                _model = CrossEncoder(MODEL_NAME)
    return _model


def passage(title: str, summary: str, content: str) -> str:
    body = _FRONTMATTER_RE.sub("", content or "", count=1).strip()
    return f"{title}. {summary}\n\n{body}"[:PASSAGE_CHARS]


def scores(query: str, passages: list[str]) -> list[float]:
    """One relevance logit per passage (higher is better). Raises if the model cannot run."""
    # The same lock as `embeddings.encode`: both models run on torch, and concurrent use is the
    # suspect in a segfault seen there on Apple silicon.
    with embeddings._encode_lock:
        out = get_model().predict([(query, p) for p in passages])
    return [float(s) for s in out]


def _unit(values: list[float]) -> list[float]:
    lo, hi = min(values), max(values)
    if hi - lo < 1e-12:
        return [1.0] * len(values)
    return [(v - lo) / (hi - lo) for v in values]


def reorder(query: str, ranked: list[tuple], limit: int, variant: str) -> list[tuple]:
    """`ranked` (7-tuples, best first, score last) reordered under `variant`, cut to `limit`.

    A failure leaves the blended order in place and is logged: the experiment must never cost
    a search its results.
    """
    if len(ranked) < 2:
        return ranked[:limit]
    try:
        logits = scores(query, [passage(r[1], r[3], r[4]) for r in ranked])
    except Exception as e:
        log.warning("cross_encoder_failed", error=str(e), error_type=type(e).__name__)
        return ranked[:limit]
    if variant == CROSS_ENCODER_BLEND_EXPERIMENT:
        first, second = _unit([float(r[6]) for r in ranked]), _unit(logits)
        final = [(a + b) / 2 for a, b in zip(first, second, strict=True)]
    else:
        final = [1.0 / (1.0 + math.exp(-x)) for x in logits]
    order = sorted(range(len(ranked)), key=lambda i: (final[i], -i), reverse=True)
    return [(*ranked[i][:6], final[i]) for i in order[:limit]]
