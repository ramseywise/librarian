"""Sections as a ranking signal: the `section-*` experiments, off by default.

Every function takes the mode in force (`section_mode(experiment())`) from its caller, so this
module never reads the experiment switch itself.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import duckdb

if TYPE_CHECKING:
    import numpy as np

from librarian.log_config import get_logger
from librarian.retrieval import embeddings, index

log = get_logger(__name__)

# section-sim: semantic = max(page cosine, best section cosine).
# section-blend: their mean, which damps the edge a page with many sections gets from the max.
# section-union: section-sim, plus pages whose sections are in the cosine top `limit * 3` over
# all sections, so a page BM25 missed can still enter through one section.
SECTION_SIM_EXPERIMENT = "section-sim"
SECTION_BLEND_EXPERIMENT = "section-blend"
SECTION_UNION_EXPERIMENT = "section-union"


def section_mode(variant: str) -> str:
    """The `section-*` experiment named in `variant`, or ''."""
    for name in (SECTION_UNION_EXPERIMENT, SECTION_BLEND_EXPERIMENT, SECTION_SIM_EXPERIMENT):
        if name in variant:
            return name
    return ""


def combine_section(page: float, section: float | None, mode: str) -> float:
    if section is None:
        return page
    if mode == SECTION_BLEND_EXPERIMENT:
        return (page + section) / 2
    return max(page, section)


def _section_matrix(
    con: duckdb.DuckDBPyConnection, table: str, tag_filter: str, tag_params: list
) -> tuple[list[str], np.ndarray]:
    """Every section vector of the pages `tag_filter` admits, as (paths, unit-row matrix)."""
    import numpy as np  # experiments only: the default search path needs no numpy

    stable = index.SECTION_TABLES[table]
    if not con.execute("SELECT 1 FROM duckdb_tables() WHERE table_name = ?", [stable]).fetchone():
        return [], np.zeros((0, 0), dtype=np.float32)
    rows = con.execute(
        f"SELECT s.path, s.embedding FROM {stable} s JOIN {table} USING (path) "
        f"WHERE s.embedding IS NOT NULL {tag_filter}",
        tag_params,
    ).fetchall()
    if not rows:
        return [], np.zeros((0, 0), dtype=np.float32)
    mat = np.stack([np.frombuffer(blob, dtype=np.float32) for _, blob in rows])
    mat /= np.linalg.norm(mat, axis=1, keepdims=True) + 1e-9
    return [path for path, _ in rows], mat


def with_section_signal(
    mode: str,
    query: str,
    rows: list[tuple],
    table: str,
    tag_filter: str,
    tag_params: list,
    limit: int,
) -> tuple[list[tuple], dict[str, float] | None]:
    """Experiments `section-*`: each candidate's best section cosine, and for `section-union`
    the extra candidate rows its sections bring in. On any failure, the rows unchanged."""
    import numpy as np

    try:
        q = embeddings.encode([query])[0].astype(np.float32)
        q /= np.linalg.norm(q) + 1e-9
        con = index.connect()
        try:
            paths, mat = _section_matrix(con, table, tag_filter, tag_params)
            if not paths:
                return rows, None
            sims = mat @ q
            best: dict[str, float] = {}
            for path, s in zip(paths, sims.tolist(), strict=True):
                if s > best.get(path, -1.0):
                    best[path] = s
            if mode == SECTION_UNION_EXPERIMENT:
                seen = {r[0] for r in rows}
                extra = [p for p, _ in sorted(best.items(), key=lambda kv: -kv[1]) if p not in seen]
                extra = extra[: limit * 3]
                if extra:
                    has_scores = any(r[7] is not None for r in rows)
                    placeholders = ", ".join("?" for _ in extra)
                    found = {
                        r[0]: r
                        for r in con.execute(
                            f"SELECT path, title, tags, summary, content, backlinks, embedding "
                            f"FROM {table} WHERE path IN ({placeholders})",
                            extra,
                        ).fetchall()
                    }
                    rows = [
                        *rows,
                        *((*found[p], 0.0 if has_scores else None) for p in extra if p in found),
                    ]
        finally:
            con.close()
        return rows, best
    except Exception as e:
        log.warning("section_signal_failed", error=str(e))
        return rows, None
