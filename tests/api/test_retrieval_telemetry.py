"""Retrieval telemetry + tombstone index exclusion (knowledge-compaction plan Steps 1–3)."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Never

import duckdb
import pytest

from librarian import retrieval
from librarian.config import get_settings
from librarian.retrieval import corpus, embeddings, index

if TYPE_CHECKING:
    from pathlib import Path


def test_log_retrieval_appends_valid_json_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(corpus, "LOGS_DIR", tmp_path / "logs")
    monkeypatch.setattr(corpus, "RETRIEVAL_LOG", tmp_path / "logs" / "retrieval.jsonl")

    corpus.log_retrieval("search_wiki", query="crag", domain="rag", n_results=3)

    lines = (tmp_path / "logs" / "retrieval.jsonl").read_text().splitlines()
    assert len(lines) == 1
    entry = json.loads(lines[0])
    assert entry["tool"] == "search_wiki"
    assert entry["query"] == "crag"
    assert entry["n_results"] == 3
    assert "ts" in entry


@pytest.mark.parametrize("caller", ["", "other-repo"])
def test_a_line_names_its_caller_only_when_one_is_set(
    caller: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(corpus, "LOGS_DIR", tmp_path)
    monkeypatch.setattr(corpus, "RETRIEVAL_LOG", tmp_path / "retrieval.jsonl")
    monkeypatch.setenv("LIBRARIAN_CALLER", caller)
    get_settings.cache_clear()
    try:
        corpus.log_retrieval("search_wiki", query="crag")
    finally:
        monkeypatch.delenv("LIBRARIAN_CALLER")
        get_settings.cache_clear()

    entry = json.loads((tmp_path / "retrieval.jsonl").read_text())
    assert entry.get("caller") == (caller or None)


class _ExplodingPath:
    def mkdir(self, *a: object, **k: object) -> Never:
        raise OSError("read-only filesystem")


def test_log_retrieval_never_raises(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(corpus, "LOGS_DIR", _ExplodingPath())
    # Must not propagate — telemetry can never break retrieval
    corpus.log_retrieval("read_page", path="data/wiki/x.md", found=True)


@pytest.fixture()
def tmp_wiki(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    (wiki / "alive.md").write_text(
        "---\ntitle: Alive Page\ntags: [rag, concept]\nsummary: A live page\n"
        "updated: 2026-07-17\n---\n\n# Alive Page\n\nContent. [[Retired Page]]\n"
    )
    (wiki / "retired.md").write_text(
        "---\ntitle: Retired Page\ntags: [rag, tombstone]\nsummary: Retired\n"
        "updated: 2026-07-17\n---\n\n# Retired Page\n\nSee [[Alive Page]] — supersedes\n"
    )
    (wiki / "_index.md").write_text(
        "---\ntitle: Index\ntags: [meta]\nsummary: TOC\nupdated: 2026-07-17\n---\n\n"
        "# Index\n\n[[Alive Page]] [[Retired Page]]\n"
    )
    monkeypatch.setattr(corpus, "WIKI_DIR", wiki)
    monkeypatch.setattr(embeddings, "HAS_EMBEDDINGS", False)
    return wiki


def test_build_index_skips_tombstones(tmp_wiki: Path, tmp_path: Path) -> None:
    con = duckdb.connect(str(tmp_path / "idx.duckdb"))
    index.build_index(con)
    paths = [r[0] for r in con.execute("SELECT path FROM pages").fetchall()]
    con.close()

    assert any("alive.md" in p for p in paths)
    assert not any("retired.md" in p for p in paths)


def test_build_index_skips_underscore_files(tmp_wiki: Path, tmp_path: Path) -> None:
    """_index.md/_conflicts.md are meta files — never indexed, never counted as backlinks."""
    con = duckdb.connect(str(tmp_path / "idx.duckdb"))
    index.build_index(con)
    rows = con.execute("SELECT path, backlinks FROM pages").fetchall()
    con.close()

    from pathlib import Path

    assert not any(Path(path).name.startswith("_") for path, _ in rows)
    # _index.md links [[Alive Page]]; excluded from the corpus it must not inflate counts
    alive_backlinks = next(bl for path, bl in rows if "alive.md" in path)
    assert alive_backlinks == 0


def test_tombstone_still_readable(tmp_wiki: Path) -> None:
    content = retrieval.read_page.fn if hasattr(retrieval.read_page, "fn") else retrieval.read_page
    result = content(str(tmp_wiki / "retired.md"))
    assert "supersedes" in result


def test_a_search_line_names_what_ranked_it(
    tmp_wiki: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from librarian.retrieval import ranking

    monkeypatch.setattr(corpus, "DB_PATH", tmp_path / "idx.duckdb")
    ranking.search_rows("content")

    entry = json.loads((tmp_path / "logs" / "retrieval.jsonl").read_text().splitlines()[-1])
    assert entry["index_build"] is None  # library mode: no handle
    assert entry["embedding_model"] is None  # embeddings off in the fixture
    assert entry["ranking"]["text"] == ranking.TEXT_WEIGHT
    assert entry["ranking"]["semantic"] == ranking.SEMANTIC_WEIGHT


def test_serving_version_names_the_loaded_build(monkeypatch: pytest.MonkeyPatch) -> None:
    from librarian.retrieval import ranking

    monkeypatch.setattr(index, "get_handle", lambda: type("H", (), {"build_id": "abc123def456"})())
    assert ranking.serving_version()["index_build"] == "abc123def456"
