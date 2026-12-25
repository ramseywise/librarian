"""Ranked retrieval over the index: BM25 candidates, semantic rerank, typed-edge expansion.

Shared by the MCP tool, the chat agent and the eval harness. Search blends BM25 and cosine
similarity equally, then a cross-encoder reorders those candidates (`cross_encoder`, mean of
the two scaled scores; `LIBRARIAN_RERANKER=none` stops after the blend); backlinks are
deliberately not a ranking signal. Ranking changes must clear
`make eval-gate` on all six arms (see CLAUDE.md, "Eval gate").

This module is the search core and the one place the experiment switch is read. The stages
live beside it: `candidates` (BM25, LIKE fallback, cosine union), `blend` (the score and a
page's best section), `section_signal` (the `section-*` experiments) and `expansion` (typed
edges). Their names are re-exported here, where callers and tests have always found them.
"""

from __future__ import annotations

import threading
from collections.abc import Iterator
from contextlib import contextmanager

import duckdb

from librarian.log_config import get_logger
from librarian.observability import experiment, timed
from librarian.retrieval import (
    blend,
    candidates,
    corpus,
    cross_encoder,
    embeddings,
    expansion,
    index,
    query_cache,
)
from librarian.retrieval import section_signal as _sections
from librarian.retrieval.blend import SEMANTIC_WEIGHT, TEXT_WEIGHT, best_sections
from librarian.retrieval.blend import cosine as _cosine
from librarian.retrieval.candidates import HYBRID_EXPERIMENT, domain_filter, union_candidates
from librarian.retrieval.candidates import like_candidates as _like_candidates
from librarian.retrieval.candidates import with_cosine_candidates as _with_cosine_candidates
from librarian.retrieval.section_signal import (
    SECTION_BLEND_EXPERIMENT,
    SECTION_SIM_EXPERIMENT,
    SECTION_UNION_EXPERIMENT,
)

__all__ = [
    "EXPANSION_DECAY",
    "HYBRID_EXPERIMENT",
    "SECTION_BLEND_EXPERIMENT",
    "SECTION_SIM_EXPERIMENT",
    "SECTION_UNION_EXPERIMENT",
    "SEMANTIC_WEIGHT",
    "TEXT_WEIGHT",
    "_cosine",
    "_like_candidates",
    "_with_cosine_candidates",
    "best_sections",
    "degradation_reasons",
    "disabled",
    "domain_filter",
    "prime_cache",
    "rerank",
    "search_rows",
    "serving_version",
    "union_candidates",
]

log = get_logger(__name__)


def serving_version() -> dict[str, object]:
    """What a ranking came from, for the telemetry lines: index build, embedding model, weights.

    `index_build` is the loaded build's id (the corpus id it was built from), or None without a
    handle (library mode, tests). Read from the handle, not recomputed: it is on every search.
    A request that started on the previous build just before a swap is logged with the new one.
    """
    handle = index.get_handle()
    return {
        "index_build": handle.build_id if handle is not None else None,
        "embedding_model": embeddings.MODEL_NAME if embeddings.HAS_EMBEDDINGS else None,
        "ranking": {
            "text": TEXT_WEIGHT,
            "semantic": SEMANTIC_WEIGHT,
            "reranker": cross_encoder.mode(experiment()) if embeddings.HAS_EMBEDDINGS else "",
            "experiment": experiment(),
        },
    }


def _section_mode() -> str:
    """The `section-*` experiment in force, or ''."""
    return _sections.section_mode(experiment())


def _combine_section(page: float, section: float | None) -> float:
    return _sections.combine_section(page, section, _section_mode())


def _with_section_signal(
    query: str, rows: list[tuple], table: str, tag_filter: str, tag_params: list, limit: int
) -> tuple[list[tuple], dict[str, float] | None]:
    return _sections.with_section_signal(
        _section_mode(), query, rows, table, tag_filter, tag_params, limit
    )


def rerank(
    query: str, rows: list[tuple], limit: int, section_sims: dict[str, float] | None = None
) -> list[tuple]:
    """`blend.rerank` under the section experiment in force (none by default)."""
    mode = _section_mode() if section_sims is not None else ""
    return blend.rerank(query, rows, limit, section_sims, mode)


# ---------------------------------------------------------------------------
# Search core
# ---------------------------------------------------------------------------


def degradation_reasons(
    con: duckdb.DuckDBPyConnection, *, has_fts: bool, check_stale: bool = True
) -> list[str]:
    """Names of the retrieval capabilities currently missing, best-effort.

    `index.open_index()` refreshes the index, so a stale one normally self-heals before
    any search. It stays stale only when that refresh failed (unreadable page,
    write error) — which is exactly the case worth surfacing, because results
    are then served from content that no longer matches disk. `check_stale=False` skips that
    probe for a caller that has just refreshed the index: one freshness pass per request.
    `embeddings_unavailable` means ranking is text only although this process has the
    embeddings extra: the model failed to load or encode, or the index was built without
    vectors (every row NULL).
    """
    reasons: list[str] = []
    if not has_fts:
        reasons.append("no_fts")
    try:
        unembedded = embeddings.HAS_EMBEDDINGS and index.built_without_embeddings(con)
    except Exception as e:  # never let a health probe break retrieval
        log.warning("degradation_probe_failed", error=str(e))
        unembedded = False
    if embeddings.LOAD_ERROR or unembedded:
        reasons.append("embeddings_unavailable")
    try:
        if check_stale and (index.stale_pages(con) or index.has_deleted_pages(con)):
            reasons.append("stale_index")
    except Exception as e:  # never let a health probe break retrieval
        log.warning("degradation_probe_failed", error=str(e))
    return reasons


def search_rows(
    query: str, domain: str = "", limit: int = 10, tool: str = "search_wiki", expand: bool = False
) -> tuple[list[tuple], list[str]]:
    """Ranked search (see `_search_rows`), inside a `search` span.

    The span records the query's length, never its text.
    """
    with timed(
        "search", **{"search.query_length": len(query), "search.limit": limit, "search.tool": tool}
    ) as sp:
        key = query_cache.scope(domain, limit, expand, experiment())
        if (
            key is not None
            and query_cache.cache.prime_wanted
            and query_cache.cache.primed_build != key[0]
            and threading.current_thread().name != "prime-query-cache"
            and query_cache.cache.claim_priming(key[0])
        ):
            # A build this process has not primed yet: prime it, off this request.
            threading.Thread(target=prime_cache, name="prime-query-cache", daemon=True).start()
        hit = query_cache.cache.get(key, query) if key is not None else None
        sp.set_attribute("search.cache", hit.kind if hit else "")
        if hit is not None:
            # Still one telemetry line per search, so repeat rates stay measurable.
            corpus.log_retrieval(
                tool,
                query=query,
                domain=domain,
                n_results=len(hit.rows),
                top_paths=[r[0] for r in hit.rows[:5]],
                degraded=[],
                cache=hit.kind,
                cache_similarity=round(hit.similarity, 3),
                **serving_version(),
            )
            sp.set_attribute("search.result_count", len(hit.rows))
            sp.set_attribute("search.degraded", "")
            return hit.rows, []
        rows, degraded = _search_rows(query, domain, limit, tool, expand)
        if key is not None and rows and not degraded and query_cache.current(key):
            query_cache.cache.put(key, query, rows)
        sp.set_attribute("search.result_count", len(rows))
        sp.set_attribute("search.degraded", ",".join(degraded))
        return rows, degraded


# The (domain, limit) pairs the tools search with: the chat agent's wiki and lesson searches,
# then the MCP `search_wiki` default and its lessons section. A core query is primed under each.
PRIMED_SCOPES = (("", 8), (corpus.COURSE_DOMAIN, 6), ("", 10), (corpus.COURSE_DOMAIN, 3))


def prime_cache() -> int:
    """Search each core query under every tool scope and pin the results. Never raises.

    Returns the number of entries stored: 0 without a loaded build, with the cache off, or
    with no core-queries file. Logged in `logs/retrieval.jsonl` under the tool `cache_prime`.
    """
    stored = 0
    try:
        for domain, limit in PRIMED_SCOPES:
            key = query_cache.scope(domain, limit, False, experiment())
            # Claim the build before `prime_wanted` lets a search start a second priming.
            if key is not None:
                query_cache.cache.claim_priming(key[0])
            query_cache.cache.prime_wanted = True
            if key is None:
                return 0
            for query in query_cache.core_queries():
                rows, degraded = _search_rows(query, domain, limit, "cache_prime", False)
                if rows and not degraded and query_cache.current(key):
                    query_cache.cache.put(key, query, rows, pinned=True)
                    stored += 1
    except Exception as e:  # priming is an optimisation
        log.warning("query_cache_prime_failed", error=str(e), error_type=type(e).__name__)
    log.info("query_cache_primed", entries=stored)
    return stored


def _search_rows(
    query: str, domain: str, limit: int, tool: str, expand: bool
) -> tuple[list[tuple], list[str]]:
    """Ranked search returning raw rows — the single search core.

    An empty `domain` searches the wiki only, as does any wiki directory or tag.
    `course` or `course/<subject>` searches lessons only. The corpora have separate
    BM25 statistics, so their scores are not comparable and are never merged here.

    Returns `(rows, degraded)`: up to `limit` 7-tuples (path, title, tags,
    summary, content, backlinks, score) best first, plus the names of any
    retrieval capabilities that were unavailable for this query (`no_fts`,
    `stale_index`) — empty when the pipeline ran at full strength. Callers that
    surface results to a model or a human are expected to pass that list on;
    silently serving LIKE-fallback results as if they were BM25-ranked is what
    this second element exists to prevent.

    Candidates come from BM25 (DuckDB fts); falls back to a tokenized per-term
    LIKE match when fts is unavailable or matches nothing. Logs retrieval
    telemetry under `tool`.

    expand=True additionally merges pages one typed hop from the results into
    the ranked rows (LIB-114 Step 2). Default off — production `search_wiki`
    keeps its prose expansion section; this path is exercised by the eval.
    """
    table = "pages"
    if corpus.is_course_domain(domain):
        table = "course_pages"
        course_dir = corpus.resolve_course_dir(domain)
        if course_dir is None:
            corpus.log_retrieval(
                tool,
                query=query,
                domain=domain,
                n_results=0,
                top_paths=[],
                degraded=[],
                **serving_version(),
            )
            return [], []
        tag_filter, tag_params = "AND starts_with(path, ?)", [f"{course_dir.as_posix()}/"]
    else:
        tag_filter, tag_params = domain_filter(domain)

    con = index.open_index()
    try:
        rows: list[tuple] = []
        fts_ok = index.ensure_fts(con)
        degraded = degradation_reasons(con, has_fts=fts_ok, check_stale=False)
        if fts_ok:
            try:
                rows = candidates.bm25_candidates(con, query, tag_filter, tag_params, limit, table)
            except Exception as e:
                # fts loaded but the query failed — results are about to come
                # from LIKE, so this is the same degradation as no fts at all.
                log.warning("fts_query_failed", error=str(e))
                rows = []
                if "no_fts" not in degraded:
                    degraded.append("no_fts")

        if not rows:
            rows = _like_candidates(con, query, tag_filter, tag_params, limit, table)
    finally:
        con.close()

    if degraded:
        log.warning("retrieval_degraded", tool=tool, reasons=degraded)

    if HYBRID_EXPERIMENT in experiment() and embeddings.HAS_EMBEDDINGS:
        rows = _with_cosine_candidates(query, rows, table, tag_filter, tag_params, limit)

    section_sims = None
    if _section_mode() and embeddings.HAS_EMBEDDINGS:
        rows, section_sims = _with_section_signal(query, rows, table, tag_filter, tag_params, limit)

    if not rows:
        corpus.log_retrieval(
            tool,
            query=query,
            domain=domain,
            n_results=0,
            top_paths=[],
            degraded=degraded,
            **serving_version(),
        )
        return [], degraded

    ce_mode = cross_encoder.mode(experiment()) if embeddings.HAS_EMBEDDINGS else ""
    # The cross-encoder reorders every candidate, so the blend must not cut the list first.
    ranked = rerank(query, rows, len(rows) if ce_mode else limit, section_sims)
    if ce_mode:
        failures: list[str] = []
        ranked = cross_encoder.reorder(query, ranked, limit, ce_mode, failures)
        if failures or cross_encoder.LOAD_ERROR:
            degraded.append("reranker_unavailable")  # first-stage order only
            log.warning("retrieval_degraded", tool=tool, reasons=degraded)
    if embeddings.LOAD_ERROR and "embeddings_unavailable" not in degraded:
        degraded.append("embeddings_unavailable")  # the rerank itself failed: text order only
        log.warning("retrieval_degraded", tool=tool, reasons=degraded)
    expansion_edges: list[tuple[str, str, str]] = []
    if expand:
        ranked, expansion_edges = _expand_rows(ranked, limit)
    extra = {"expansion_edges": expansion_edges} if expansion_edges else {}
    corpus.log_retrieval(
        tool,
        query=query,
        domain=domain,
        n_results=len(ranked),
        top_paths=[r[0] for r in ranked[:5]],
        degraded=degraded,
        **serving_version(),
        **extra,
    )
    return ranked, degraded


# Score multiplier for expanded pages relative to the best seed that reached
# them. Pre-registered at 0.5 (plan LIB-114, Open Question 4); the eval's
# sensitivity check overrides the module global, so read at call time.
EXPANSION_DECAY = 0.5


def _expand_rows(ranked: list[tuple], limit: int) -> tuple[list[tuple], list[tuple[str, str, str]]]:
    return expansion.expand_rows(ranked, limit, EXPANSION_DECAY)


@contextmanager
def disabled(*capabilities: str) -> Iterator[None]:
    """Run a block with `"fts"` (BM25) and/or `"embeddings"` (semantic rerank) switched off.

    The eval harness's `nofts` and `lex` arms.

    The index is built first, while both still work: a rebuild triggered inside the block
    would persist an embedding-less index that later arms silently rank against, and the arm
    would measure a degraded index instead of degraded retrieval.
    """
    index.open_index().close()
    saved_fts, saved_emb = index.ensure_fts, embeddings.HAS_EMBEDDINGS
    unknown = set(capabilities) - {"fts", "embeddings"}
    if unknown:
        raise ValueError(f"unknown retrieval capability: {sorted(unknown)}")
    if "fts" in capabilities:
        index.ensure_fts = lambda con: False
    if "embeddings" in capabilities:
        embeddings.HAS_EMBEDDINGS = False
    try:
        yield
    finally:
        index.ensure_fts = saved_fts
        embeddings.HAS_EMBEDDINGS = saved_emb
