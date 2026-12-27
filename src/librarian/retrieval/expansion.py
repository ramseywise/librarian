"""Typed-edge expansion of a ranking: pages one `prerequisite-for` / `extends` hop away.

Which edges are walked is `graph_expansion.expand_one_hop`; this merges what it finds into
ranked rows.
"""

from __future__ import annotations

from librarian.retrieval import index
from librarian.retrieval.graph_expansion import expand_one_hop


def expand_rows(
    ranked: list[tuple], limit: int, decay: float
) -> tuple[list[tuple], list[tuple[str, str, str]]]:
    """Merge one-hop typed neighbours into ranked rows (LIB-114 Step 2).

    Each neighbour scores `decay` × the best score among the seeds that
    reached it. The merge is a stable sort by score with direct rows first, so
    an expanded page never displaces a direct hit whose score meets or exceeds
    its own — it fills ranks after the last such hit. Returns the re-capped
    rows plus the fired edges as (seed, neighbour, relationship) triples.
    """
    seed_scores = {r[0]: r[6] for r in ranked}
    con = index.connect()  # the search just refreshed the index; one freshness pass per request
    try:
        edges = con.execute("SELECT source_path, target_path, relationship FROM edges").fetchall()
        neighbours = expand_one_hop(list(seed_scores), edges, max_expansions=limit)
        if not neighbours:
            return ranked, []
        placeholders = ", ".join("?" for _ in neighbours)
        nb_rows = {
            row[0]: row
            for row in con.execute(
                f"SELECT path, title, tags, summary, content, backlinks FROM pages "
                f"WHERE path IN ({placeholders})",
                [path for path, _, _ in neighbours],
            ).fetchall()
        }
    finally:
        con.close()

    expanded: list[tuple] = []
    fired: list[tuple[str, str, str]] = []
    for nb_path, rel, seeds in neighbours:
        nb_row = nb_rows.get(nb_path)
        if nb_row is None:
            continue
        expanded.append((*nb_row, decay * max(seed_scores[s] for s in seeds)))
        fired.extend((seed, nb_path, rel) for seed in sorted(seeds))

    # Stable sort: equal scores keep direct-before-expanded order, and expanded
    # rows keep expand_one_hop's distinct-seed-count ordering among themselves.
    merged = ranked + expanded
    merged.sort(key=lambda r: r[6], reverse=True)
    return merged[:limit], fired
