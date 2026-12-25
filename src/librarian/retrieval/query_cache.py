"""A small cache of search results for queries that come back, exact or reworded.

A hit skips the candidate query and the rerank and returns the rows the same search produced
earlier. Two queries share an entry when they are the same after normalising, or when their
embeddings are close *and* they use the same content words.

The second condition is there because cosine alone cannot tell a rewording from an opposite.
Measured 2026-12-25 with all-MiniLM-L6-v2: "explain hybrid search" against "how does hybrid
search work" scores 0.948, while "short-term memory in agents" against "long-term memory in
agents" and "advantages of fine-tuning" against "disadvantages of fine-tuning" both score 0.954.
No threshold separates those, so a semantic hit also needs equal content-word sets.

Only a process serving a loaded index build caches (the API, the MCP server). An entry is tied
to that build's id, so a rebuild or a reload empties the cache in effect. Library mode (the CLI,
the eval harness, tests) refreshes the index from disk on every search and has no build id to
tie an entry to, so it never caches. Degraded results are never stored.

Core questions: `data/wiki/_core_queries.txt` lists the questions worth answering from the cache
from the first ask. `ranking.prime_cache` runs each at startup under every scope the tools
search with and pins the results, so ordinary traffic cannot evict them.
"""

from __future__ import annotations

import re
import threading
from collections import OrderedDict
from dataclasses import dataclass
from typing import TYPE_CHECKING

from librarian.config import get_settings
from librarian.log_config import get_logger
from librarian.retrieval import corpus, embeddings, index

if TYPE_CHECKING:
    import numpy as np

log = get_logger(__name__)

CORE_QUERIES_FILE = "_core_queries.txt"
EXACT = "exact"
SEMANTIC = "semantic"

# Words that carry the form of a question and not its subject. Two queries that differ only in
# these are candidates for a semantic hit; a difference in any other word is a miss.
_FILLER = frozenset(
    [
        "a",
        "an",
        "the",
        "is",
        "are",
        "was",
        "were",
        "be",
        "do",
        "does",
        "did",
        "can",
        "could",
        "should",
        "would",
        "will",
        "i",
        "we",
        "you",
        "me",
        "my",
        "our",
        "to",
        "of",
        "in",
        "on",
        "for",
        "with",
        "about",
        "it",
        "this",
        "that",
        "there",
        "what",
        "which",
        "who",
        "how",
        "why",
        "when",
        "where",
        "explain",
        "describe",
        "define",
        "tell",
        "show",
        "give",
        "work",
        "works",
        "working",
        "mean",
        "means",
        "meaning",
        "use",
        "used",
        "please",
        "and",
        "or",
    ]
)
_WORD = re.compile(r"[a-z0-9]+(?:[-_.][a-z0-9]+)*")

# A scope is everything besides the query text that decides the result.
Scope = tuple[str, str, int, bool, str, bool]


@dataclass(frozen=True)
class Hit:
    rows: list[tuple]
    kind: str  # EXACT or SEMANTIC
    similarity: float


@dataclass
class _Entry:
    scope: Scope
    normal: str
    words: tuple[str, ...]
    vector: np.ndarray | None
    rows: list[tuple]
    pinned: bool = False


def normalise(query: str) -> str:
    """Lower case, one space between words, no punctuation at the ends."""
    return " ".join(query.lower().split()).strip(" ?!.,;:")


def content_words(query: str) -> tuple[str, ...]:
    """The query's words without question filler, plural `s` dropped, in the order asked:
    "migrate sql to python" and "migrate python to sql" are different questions."""
    words = []
    for word in _WORD.findall(query.lower()):
        if word in _FILLER:
            continue
        words.append(word[:-1] if len(word) > 3 and word.endswith("s") else word)
    return tuple(words)


def scope(domain: str, limit: int, expand: bool, experiment: str) -> Scope | None:
    """The cache scope for a search, or None when this process must not cache."""
    if get_settings().query_cache_size <= 0:
        return None
    handle = index.get_handle()
    build = handle.build_id if handle is not None else None
    if build is None:
        return None
    return (build, domain, limit, expand, experiment, embeddings.HAS_EMBEDDINGS)


def current(key_scope: Scope) -> bool:
    """Whether `key_scope` still names the loaded build. A search that began on a build since
    replaced must not store its rows: they are stale, and `put` drops every other build's
    entries, which would empty the live build's, primed ones included."""
    handle = index.get_handle()
    return handle is not None and handle.build_id == key_scope[0]


class QueryCache:
    """Least-recently-used entries, checked exact first and then by meaning."""

    def __init__(self) -> None:
        self._entries: OrderedDict[tuple[Scope, str], _Entry] = OrderedDict()
        self._lock = threading.Lock()
        # The build whose core queries were last primed (see `ranking.prime_cache`), or None.
        self.primed_build: str | None = None
        # Set by the first `prime_cache` call: this process primes, so a later build (or one
        # that was still building at startup) is primed on its first search.
        self.prime_wanted = False

    def __len__(self) -> int:
        return len(self._entries)

    def claim_priming(self, build: str) -> bool:
        """Record `build` as the one being primed. False when it already was: one priming
        per build, however many searches arrive while it runs."""
        with self._lock:
            if self.primed_build == build:
                return False
            self.primed_build = build
            return True

    def clear(self) -> None:
        with self._lock:
            self._entries.clear()

    def get(self, key_scope: Scope, query: str) -> Hit | None:
        normal = normalise(query)
        with self._lock:
            entry = self._entries.get((key_scope, normal))
            if entry is not None:
                self._entries.move_to_end((key_scope, normal))
                return Hit(list(entry.rows), EXACT, 1.0)
            words = content_words(query)
            peers = [
                e
                for e in self._entries.values()
                if e.scope == key_scope and e.vector is not None and e.words == words
            ]
        if not peers or not words:
            return None
        vector = _vector(query)
        if vector is None:
            return None
        threshold = get_settings().query_cache_similarity
        best = max(peers, key=lambda e: float(e.vector @ vector))  # type: ignore[operator]
        similarity = float(best.vector @ vector)  # type: ignore[operator]
        if similarity < threshold:
            return None
        with self._lock:
            if (best.scope, best.normal) in self._entries:
                self._entries.move_to_end((best.scope, best.normal))
        return Hit(list(best.rows), SEMANTIC, similarity)

    def put(self, key_scope: Scope, query: str, rows: list[tuple], *, pinned: bool = False) -> None:
        """Store `rows`. A pinned entry (a core query) is never evicted for room, only by a
        new build, and does not count against the size."""
        normal = normalise(query)
        vector = _vector(query)
        size = get_settings().query_cache_size
        with self._lock:
            old = self._entries.get((key_scope, normal))
            pinned = pinned or (old is not None and old.pinned)
            entry = _Entry(key_scope, normal, content_words(query), vector, list(rows), pinned)
            # Entries of an older build can never be hit again: drop them now.
            for key in [k for k in self._entries if k[0][0] != key_scope[0]]:
                del self._entries[key]
            self._entries[(key_scope, normal)] = entry
            self._entries.move_to_end((key_scope, normal))
            loose = [k for k, e in self._entries.items() if not e.pinned]
            for key in loose[: max(0, len(loose) - size)]:
                del self._entries[key]


def _vector(query: str) -> np.ndarray | None:
    """The query's unit embedding, or None when embeddings are unavailable."""
    if not embeddings.HAS_EMBEDDINGS or embeddings.LOAD_ERROR:
        return None
    try:
        vec = embeddings.encode([query])[0]
    except Exception as e:  # the cache is an optimisation: never let it break a search
        log.warning("query_cache_encode_failed", error=str(e))
        return None
    norm = float((vec @ vec) ** 0.5)
    return vec / norm if norm else None


def core_queries() -> list[str]:
    """The curated core questions (`data/wiki/_core_queries.txt`): one per line, `#` comments."""
    try:
        text = (corpus.WIKI_DIR / CORE_QUERIES_FILE).read_text(encoding="utf-8")
    except OSError:
        return []
    lines = (line.strip() for line in text.splitlines())
    return [line for line in lines if line and not line.startswith("#")]


cache = QueryCache()
