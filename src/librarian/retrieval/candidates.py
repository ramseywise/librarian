"""Where ranking's candidates come from: BM25, the LIKE fallback, and the cosine union.

`ranking._search_rows` asks these for up to `limit * 3` rows and reranks them. Nothing here
scores a row for the final order.
"""

from __future__ import annotations

import duckdb

from librarian.log_config import get_logger
from librarian.retrieval import corpus, embeddings, index
from librarian.retrieval.blend import cosine

log = get_logger(__name__)


def domain_filter(domain: str) -> tuple[str, list]:
    """SQL fragment + params scoping a query to a domain (directory OR tag).

    Match on directory OR domain tag, not either/or: a page can live in one
    subject directory while carrying another domain's tag (e.g. an interview
    guide filed under foundations/ but tagged `interview`). Filtering by path
    alone silently drops those from a --domain search.
    """
    if not domain:
        return "", []
    domain_dir = corpus.resolve_domain_dir(domain)
    if domain_dir:
        return (
            "AND (path LIKE ? OR lower(tags) LIKE '%' || lower(?) || '%')",
            [str(domain_dir) + "/%", domain],
        )
    return "AND lower(tags) LIKE '%' || lower(?) || '%'", [domain]


_QUERY_PUNCTUATION = "?!.,:;\"'()"


def like_candidates(
    con: duckdb.DuckDBPyConnection,
    query: str,
    tag_filter: str,
    tag_params: list,
    limit: int,
    table: str = "pages",
) -> list[tuple]:
    """Tokenized per-term OR LIKE fallback when fts is unavailable or matches nothing.

    Each whitespace-separated term matches independently, so a multi-word query
    like "compaction strategies" still finds "strategies for compacting context"
    — the old whole-phrase LIKE required the exact phrase to appear verbatim.
    Pages matching the most terms come first: OR on words like "what" matches nearly every
    page, so sorting on backlinks alone fills the candidate cap with the best-linked pages.
    """
    terms = [t.strip(_QUERY_PUNCTUATION) for t in query.lower().split()]
    terms = [t for t in terms if t] or [query.lower()]
    term_match = "(lower(content) LIKE ? OR lower(title) LIKE ? OR lower(summary) LIKE ?)"
    term_cond = " OR ".join([term_match] * len(terms))
    terms_matched = " + ".join([f"CASE WHEN {term_match} THEN 1 ELSE 0 END"] * len(terms))
    title_cond = " OR ".join(["lower(title) LIKE ?"] * len(terms))
    like_params: list = []
    for t in terms:
        like_params += [f"%{t}%"] * 3
    sql = f"""
        SELECT path, title, tags, summary, content, backlinks, embedding, NULL AS score
        FROM {table}
        WHERE ({term_cond})
        {tag_filter}
        ORDER BY
            {terms_matched} DESC,
            CASE WHEN ({title_cond}) THEN 0 ELSE 1 END,
            backlinks DESC,
            updated DESC
        LIMIT ?
    """
    params = like_params + tag_params + like_params + [f"%{t}%" for t in terms] + [limit * 3]
    return con.execute(sql, params).fetchall()


def bm25_candidates(
    con: duckdb.DuckDBPyConnection,
    query: str,
    tag_filter: str,
    tag_params: list,
    limit: int,
    table: str = "pages",
) -> list[tuple]:
    """The BM25 top `limit * 3` as 8-tuples ending in the BM25 score. Raises if fts fails."""
    # A subquery, not an alias in WHERE: duckdb 2.0 rejects that form because
    # match_bm25 has side effects.
    sql = f"""
        SELECT * FROM (
            SELECT path, title, tags, summary, content, backlinks, embedding,
                   fts_main_{table}.match_bm25(path, ?) AS score
            FROM {table}
            WHERE TRUE {tag_filter}
        )
        WHERE score IS NOT NULL
        ORDER BY score DESC
        LIMIT ?
    """
    return con.execute(sql, [query, *tag_params, limit * 3]).fetchall()


# ---------------------------------------------------------------------------
# Hybrid candidate union (experiment, off by default)
# ---------------------------------------------------------------------------

HYBRID_EXPERIMENT = "hybrid-union"


def union_candidates(
    bm25_rows: list[tuple], all_rows: list[tuple], query_vec: list[float], k: int
) -> list[tuple]:
    """BM25 candidates plus the cosine top-k over all pages, de-duplicated by path.

    all_rows are 8-tuples whose last field is ignored. Rows that only the cosine list found get
    BM25 score 0.0 when the BM25 rows carry real scores (so the text half of the blend is 0 for
    them), else None. BM25 rows keep their order and score; added rows follow in cosine order.
    """
    seen = {r[0] for r in bm25_rows}
    scored = sorted(
        (
            (cosine(query_vec, embeddings.blob_to_floats(r[6])), i, r)
            for i, r in enumerate(all_rows)
            if r[6] and r[0] not in seen
        ),
        key=lambda t: (-t[0], t[1]),
    )
    has_scores = any(r[7] is not None for r in bm25_rows)
    extra = [(*r[:7], 0.0 if has_scores else None) for _, _, r in scored[:k]]
    return [*bm25_rows, *extra]


def with_cosine_candidates(
    query: str, rows: list[tuple], table: str, tag_filter: str, tag_params: list, limit: int
) -> list[tuple]:
    """Experiment `hybrid-union`: add the cosine top `limit * 3` over all pages to the candidates."""
    try:
        q_vec = embeddings.encode([query])[0].tolist()
        con = index.connect()
        try:
            all_rows = con.execute(
                f"SELECT path, title, tags, summary, content, backlinks, embedding, NULL "
                f"FROM {table} WHERE TRUE {tag_filter}",
                tag_params,
            ).fetchall()
        finally:
            con.close()
        return union_candidates(rows, all_rows, q_vec, limit * 3)
    except Exception as e:
        log.warning("hybrid_union_failed", error=str(e))
        return rows
