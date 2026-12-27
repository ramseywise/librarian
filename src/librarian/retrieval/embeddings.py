"""The one embedding stack: model loader, vector blobs and the page/text caches.

Everything that turns text into a vector goes through `encode`: the search index
(`librarian.retrieval.index`), query ranking (`librarian.retrieval.ranking`), the graph's
semantic edges and the course catalog. One model name (`Settings.embedding_model`), one
loader behind one lock, one blob format.

Two stores remain, because they embed different text and key it differently, so they cannot share
rows without changing ranking: the DuckDB search index keeps a vector per page embedded from the
*whole file text* (frontmatter included, first 600 characters), keyed by path and content hash,
with the model name and dimension in its `meta`. The caches here (`compute_embeddings`,
`encode_texts_cached`) embed `title. summary` plus the *body*, for the graph and the catalog.
Embedding the body in the index was measured on 2026-11-07 and lowered the retrieval eval gate
(sem MRR 0.863 to 0.843, under its 0.85 floor), so the two still disagree on purpose.

numpy and sentence-transformers are optional (the `api` extra): `import` of this module needs
neither, so the MCP server runs without them and search falls back to text-only ranking.
"""

from __future__ import annotations

import hashlib
import importlib.util
import os
import struct
import threading
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING

import duckdb
import frontmatter

from librarian.config import get_settings
from librarian.log_config import get_logger
from librarian.retrieval.corpus import is_under_private
from librarian.wiki.common import fm

# Imported where used: torch and sklearn cost seconds, and a warm restart needs neither.
if TYPE_CHECKING:
    import numpy as np
    from sentence_transformers import SentenceTransformer

# Checked, not imported: importing sentence_transformers pulls in torch, which took 4-13 s of
# API startup. Tests and the eval harness flip this to force the text-only path.
HAS_EMBEDDINGS = importlib.util.find_spec("sentence_transformers") is not None

log = get_logger(__name__)

WIKI_DIR = get_settings().wiki_dir
CACHE_DB = get_settings().embeddings_cache_path
MODEL_NAME = get_settings().embedding_model

_model: SentenceTransformer | None = None
# The API runs warmup() and the course-catalog build on separate executor threads at
# startup; without the lock both can see None and load the model twice.
_model_lock = threading.Lock()
# compute_embeddings is reached from the event loop (/api/edges/semantic, /api/layout/umap)
# and from executor threads (course-catalog build); concurrent INSERT OR REPLACE on the
# same DuckDB file fails with a primary-key violation, so callers take turns.
_cache_lock = threading.Lock()
# Model load and encode take turns across threads: concurrent use is the suspect, not
# established, in a segfault seen in torch's MPS copy path on Apple silicon.
_encode_lock = threading.Lock()

# The last failure to load the model or encode, or "" while there is none. Search then runs on
# text alone, and /readyz and the retrieval `degraded` list say so.
LOAD_ERROR = ""


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        with _model_lock:
            if _model is None:
                from sentence_transformers import SentenceTransformer

                try:
                    _model = SentenceTransformer(MODEL_NAME)
                except Exception as exc:
                    record_load_error(exc)
                    raise
    return _model


def record_load_error(exc: BaseException) -> None:
    global LOAD_ERROR
    LOAD_ERROR = f"{type(exc).__name__}: {exc}"


def embeddings_unavailable() -> bool:
    """True when the semantic rerank cannot run: the extra is missing or the model failed."""
    return not HAS_EMBEDDINGS or bool(LOAD_ERROR)


def embeddings_ready() -> bool:
    """True when the semantic rerank is off, or the model is loaded (the API's `/readyz`)."""
    return not HAS_EMBEDDINGS or _model is not None


def encode(texts: list[str]) -> np.ndarray:
    """Unit-length vectors for `texts`, one row each (the only call site of `model.encode`).

    A failure is recorded in `LOAD_ERROR` and raised; a success clears it, so one transient
    failure does not mark every later search degraded or stop re-embedding until a restart.
    """
    global LOAD_ERROR
    with _encode_lock:
        try:
            vecs = get_model().encode(texts, normalize_embeddings=True)
        except Exception as exc:
            record_load_error(exc)
            raise
    LOAD_ERROR = ""
    return vecs


def warmup() -> None:
    """Load the model now. A failure is recorded (see `LOAD_ERROR`), not raised."""
    try:
        encode(["warmup"])
    except Exception as exc:
        record_load_error(exc)
        log.error("embeddings.warmup.failed", error=LOAD_ERROR)


def _wiki_files() -> list[Path]:
    """Public, live pages only: no `private/` tree (any mode) and no tombstones."""
    private = WIKI_DIR / "private"
    return sorted(
        f
        for f in WIKI_DIR.rglob("*.md")
        if not f.name.startswith("_") and not is_under_private(f, private) and not _tombstone(f)
    )


def _tombstone(md_file: Path) -> bool:
    try:
        tags = fm(frontmatter.load(md_file)).get("tags") or []
    except Exception:  # unreadable page: leave it out of the embeddings
        return True
    return "tombstone" in tags


def page_text(title: str, summary: str, body: str) -> str:
    """The text the graph and the catalog embed a page as: title, summary, start of the body."""
    return f"{title}. {summary}\n\n{body[:600]}"


def _page_text(md_file: Path) -> str:
    post = frontmatter.load(md_file)
    title = str(post.get("title") or md_file.stem)
    return page_text(title, str(post.get("summary") or ""), post.content)


def _content_hash(md_file: Path) -> str:
    return hashlib.sha256(md_file.read_bytes()).hexdigest()[:16]


def _open_cache() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect(str(CACHE_DB))
    con.execute("""
        CREATE TABLE IF NOT EXISTS embeddings (
            path         TEXT PRIMARY KEY,
            content_hash TEXT,
            vector       BLOB,
            model_name   TEXT DEFAULT ''
        )
    """)
    # Add model_name column if missing (migration from old schema)
    cols = {r[1] for r in con.execute("PRAGMA table_info('embeddings')").fetchall()}
    if "model_name" not in cols:
        con.execute("ALTER TABLE embeddings ADD COLUMN model_name TEXT DEFAULT ''")
    # Invalidate cache if model changed
    row = con.execute(
        "SELECT COUNT(*) FROM embeddings WHERE model_name != ?", [MODEL_NAME]
    ).fetchone()
    stale = row[0] if row else 0
    if stale > 0:
        con.execute("DELETE FROM embeddings WHERE model_name != ?", [MODEL_NAME])
    return con


def vec_to_blob(vec: Sequence[float] | np.ndarray) -> bytes:
    """Native-order float32 blob, the format of both the index and the caches."""
    flat: list[float] = vec.tolist() if hasattr(vec, "tolist") else list(vec)  # pyright: ignore[reportAttributeAccessIssue]
    return struct.pack(f"{len(flat)}f", *flat)


def blob_to_floats(blob: bytes) -> list[float]:
    """A blob as Python floats; needs no numpy, which the search path must not require."""
    return list(struct.unpack(f"{len(blob) // 4}f", blob))


def blob_to_vec(blob: bytes) -> np.ndarray:
    import numpy as np

    return np.array(blob_to_floats(blob), dtype=np.float32)


def current_page_ids() -> list[str]:
    """Page ids compute_embeddings() would return, without reading or encoding anything."""
    return [f.stem for f in _wiki_files()]


def compute_embeddings() -> tuple[list[str], np.ndarray]:
    """Compute (or load from cache) embeddings for all wiki pages.

    Pages whose content hasn't changed since last run are served from DuckDB
    without calling the model — only new/changed pages are re-encoded.
    """
    with _cache_lock:
        return _compute_embeddings()


def _compute_embeddings() -> tuple[list[str], np.ndarray]:
    import numpy as np

    md_files = _wiki_files()
    if not md_files:
        return [], np.array([])

    con = _open_cache()
    cached: dict[str, tuple[str, np.ndarray]] = {}
    for path, chash, blob in con.execute(
        "SELECT path, content_hash, vector FROM embeddings"
    ).fetchall():
        cached[path] = (chash, blob_to_vec(blob))

    page_ids: list[str] = []
    vecs: list[np.ndarray] = []
    to_encode: list[tuple[str, str, str, str]] = []  # (path_str, page_id, text, chash)

    for md_file in md_files:
        path_str = str(md_file)
        page_id = md_file.stem
        chash = _content_hash(md_file)

        if path_str in cached and cached[path_str][0] == chash:
            page_ids.append(page_id)
            vecs.append(cached[path_str][1])
        else:
            to_encode.append((path_str, page_id, _page_text(md_file), chash))

    if to_encode:
        new_vecs = encode([t[2] for t in to_encode])
        rows = []
        for i, (path_str, page_id, _, chash) in enumerate(to_encode):
            vec = new_vecs[i]
            page_ids.append(page_id)
            vecs.append(vec)
            rows.append((path_str, chash, vec_to_blob(vec), MODEL_NAME))
        con.executemany("INSERT OR REPLACE INTO embeddings VALUES (?, ?, ?, ?)", rows)

    # Prune stale cache entries (deleted pages)
    current_paths = {str(f) for f in md_files}
    stale = [(p,) for p in cached if p not in current_paths]
    if stale:
        con.executemany("DELETE FROM embeddings WHERE path = ?", stale)

    con.close()
    return page_ids, np.array(vecs, dtype=np.float32)


def semantic_edges(
    threshold: float = 0.65, k: int | None = None, keep: set[str] | None = None
) -> list[dict]:
    """Pairs of pages whose embeddings are at least `threshold` alike.

    With `k`, each page keeps only its `k` most alike pages (still at least `threshold`), and a
    pair either page keeps is an edge: every page gets a few neighbours, where one global cut
    leaves most pages with none and hub pages with a hundred. `keep` limits both ends to those
    pages before choosing, so a page dropped later (a private one) never takes a page's slot.
    """
    import numpy as np
    from sklearn.metrics.pairwise import cosine_similarity

    page_ids, vecs = compute_embeddings()
    if keep is not None:
        rows = [i for i, p in enumerate(page_ids) if p in keep]
        page_ids, vecs = [page_ids[i] for i in rows], vecs[rows]
    if len(page_ids) < 2:
        return []
    sim = cosine_similarity(vecs)
    if k is None:
        n = len(page_ids)
        pairs = {(i, j) for i in range(n) for j in range(i + 1, n) if sim[i, j] >= threshold}
    else:
        np.fill_diagonal(sim, -1.0)
        pairs = set()
        for i, row in enumerate(sim):
            for j in np.argsort(-row)[:k]:
                if row[j] >= threshold:
                    pairs.add((min(i, int(j)), max(i, int(j))))
    edges = []
    for i, j in sorted(pairs):
        a, b = page_ids[i], page_ids[j]
        edges.append(
            {
                "id": f"sem:{a}->{b}",
                "source": a,
                "target": b,
                "data": {"edgeType": "semantic", "score": round(float(sim[i, j]), 3)},
            }
        )
    return edges


# ── Arbitrary-text embeddings with an on-disk cache (additive; used by librarian/courses/catalog.py)


def _text_key(text: str) -> str:
    """Cache key: model + text content, so a model switch or an edit misses the cache."""
    return hashlib.sha256(f"{MODEL_NAME}\0{text}".encode()).hexdigest()[:24]


def encode_texts_cached(texts: list[str], cache_file: Path) -> np.ndarray:
    """Normalised embeddings for `texts`, one row each, cached on disk by content hash.

    The cache is an .npz of (keys, vecs) owned by one caller per file. Only texts whose
    hash is not cached are encoded, so a warm restart loads no model at all. The file is
    rewritten (atomically) only when something was encoded or pruned, and pruned to the
    current texts so it never grows past the live set.
    """
    import numpy as np

    keys = [_text_key(t) for t in texts]
    cached: dict[str, np.ndarray] = {}
    if cache_file.exists():
        try:
            with np.load(cache_file) as z:
                cached = dict(zip(z["keys"].tolist(), z["vecs"], strict=True))
        except (OSError, ValueError, KeyError):
            cached = {}  # unreadable or old-format cache: rebuild it

    missing = [i for i, k in enumerate(keys) if k not in cached]
    if missing:
        new = encode([texts[i] for i in missing])
        for i, vec in zip(missing, new, strict=True):
            cached[keys[i]] = np.asarray(vec, dtype=np.float32)

    live = sorted(set(keys))
    if missing or len(cached) != len(live):
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        tmp = cache_file.with_name(f"{cache_file.stem}.tmp.npz")
        vecs = np.stack([cached[k] for k in live]) if live else np.zeros((0, 0), np.float32)
        np.savez(tmp, keys=np.array(live), vecs=vecs)
        os.replace(tmp, cache_file)

    if not keys:
        return np.zeros((0, 0), dtype=np.float32)
    return np.stack([cached[k] for k in keys]).astype(np.float32)
