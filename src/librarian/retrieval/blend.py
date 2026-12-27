"""Scoring: the text and semantic blend that orders candidates, and a page's best section.

Search blends BM25 and cosine similarity equally; backlinks are deliberately not a ranking
signal. A change here must clear `make eval-gate` on all six arms (see CLAUDE.md, "Eval gate").
"""

from __future__ import annotations

from librarian.log_config import get_logger
from librarian.retrieval import embeddings, index, sections
from librarian.retrieval.section_signal import combine_section

log = get_logger(__name__)

# Measured 2026-11-05 on four golden sets. This blend beat or tied RRF on all of them, and RRF
# with a backlink channel scored MRR 0.547 on questions about uniformly sampled pages (0.767 here).
TEXT_WEIGHT = 0.5
SEMANTIC_WEIGHT = 0.5


def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    na = sum(x * x for x in a) ** 0.5
    nb = sum(x * x for x in b) ** 0.5
    return dot / (na * nb + 1e-9)


def rerank(
    query: str,
    rows: list[tuple],
    limit: int,
    section_sims: dict[str, float] | None = None,
    section_mode: str = "",
) -> list[tuple]:
    """Blend text relevance and semantic similarity, best first.

    rows are 8-tuples (path, title, tags, summary, content, backlinks, embedding,
    score); returns 7-tuples with the blended score in place of the embedding.
    BM25 rows carry a real relevance score (normalised against the max), which keeps
    how far ahead the best match is; fallback rows have score NULL, so position in the
    SQL ordering stands in. A row with no embedding scores 0 on similarity.

    Backlinks are deliberately not a signal. They say how central a page is, not whether
    it answers this query, so they buried specific pages under hubs. A golden set whose
    answers are mostly hubs will read that as an improvement: see evals/run_eval.py.

    `section_sims` (experiments `section-*` only) maps a path to its best section's cosine,
    combined with the page cosine by `combine_section` under `section_mode`.
    """
    raw_scores = [r[7] for r in rows]
    max_bm25 = max((s for s in raw_scores if s is not None), default=0.0)

    def text_score(i: int) -> float:
        s = raw_scores[i]
        if s is not None and max_bm25 > 0:
            return s / max_bm25
        return 1.0 - (i / len(rows))

    if embeddings.HAS_EMBEDDINGS and len(rows) > 1:
        try:
            q_vec = embeddings.encode([query])[0].tolist()

            def semantic(row: tuple) -> float:
                page = cosine(q_vec, embeddings.blob_to_floats(row[6])) if row[6] else 0.0
                if section_sims is None:
                    return page
                return combine_section(page, section_sims.get(row[0]), section_mode)

            scored = [
                (TEXT_WEIGHT * text_score(i) + SEMANTIC_WEIGHT * semantic(row), i, row)
                for i, row in enumerate(rows)
            ]
            # Sort on (score, -original index) so equal-scoring rows keep candidate order.
            scored.sort(key=lambda t: (t[0], -t[1]), reverse=True)
            return [(*row[:6], score) for score, _, row in scored[:limit]]
        except Exception as e:
            # Recorded so the search reports `embeddings_unavailable`: these rows are text-ordered.
            embeddings.record_load_error(e)
            log.warning("hybrid_rerank_failed", error=str(e))

    return [(*row[:6], text_score(i)) for i, row in enumerate(rows[:limit])]


# ---------------------------------------------------------------------------
# Best section of a ranked page (what search returns in full)
# ---------------------------------------------------------------------------


def best_sections(query: str, paths: list[str], table: str = "pages") -> dict[str, tuple[str, str]]:
    """For each page in `paths`, the `(heading_path, text)` of its section that best fits `query`.

    Scored only among that page's own sections, so this picks what to show and never changes
    which pages rank: `TEXT_WEIGHT` × share of query terms present + `SEMANTIC_WEIGHT` × cosine.
    Ties keep page order (the introduction first). A page with no stored sections is absent
    from the result, as is everything when the index predates the section tables: callers fall
    back to their snippet.
    """
    if not paths:
        return {}
    stable = index.SECTION_TABLES[table]
    placeholders = ", ".join("?" for _ in paths)
    con = index.open_index()
    try:
        # Ask the catalog first: on a missing table DuckDB would scan a Python object of that
        # name instead (this module imports one called `sections`).
        if not con.execute(
            "SELECT 1 FROM duckdb_tables() WHERE table_name = ?", [stable]
        ).fetchone():
            return {}
        rows = con.execute(
            f"SELECT path, ordinal, heading_path, text, embedding FROM {stable} "
            f"WHERE path IN ({placeholders}) ORDER BY path, ordinal",
            paths,
        ).fetchall()
    finally:
        con.close()

    q_vec = None
    if embeddings.HAS_EMBEDDINGS and any(r[4] for r in rows):
        try:
            q_vec = embeddings.encode([query])[0].tolist()
        except Exception as e:
            log.warning("section_query_embed_failed", error=str(e))
    terms = sections.query_terms(query)

    best: dict[str, tuple[float, str, str]] = {}
    for path, _ordinal, heading_path, text, emb in rows:
        score = TEXT_WEIGHT * sections.term_score(terms, text)
        if q_vec is not None and emb:
            score += SEMANTIC_WEIGHT * cosine(q_vec, embeddings.blob_to_floats(emb))
        if path not in best or score > best[path][0]:
            best[path] = (score, heading_path, text)
    return {path: (h, t) for path, (_, h, t) in best.items()}
