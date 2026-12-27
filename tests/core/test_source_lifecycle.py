"""A withdrawn source: what `ingest trace` finds, and that the procedure stops it being served (#234).

One temporary tree holds a raw source, the pages compiled from it, a lesson linking one of them,
a search index built by the real indexer, an embeddings cache and a content release. The source
is withdrawn, the procedure in docs/source-lifecycle.md is run, and nothing may still hold its
content. The embeddings cache is written by hand in the cache's schema (no model in tests).
"""

from __future__ import annotations

import contextlib
import io
from collections.abc import Iterator
from pathlib import Path
from unittest.mock import patch

import duckdb
import pytest

import librarian.ingest.manifest as m
from librarian.cli import GROUPS
from librarian.ingest import lifecycle as lc
from librarian.ingest import stale as s
from librarian.retrieval import corpus, embeddings, index

SECRET = "the zebrafinch figure is 41 percent"
TAKEN = "data/raw/web/taken.md"
KEPT = "data/raw/web/kept.md"


def _page(root: Path, rel: str, sources: list[str], body: str, tags: str = "rag, concept") -> Path:
    path = root / "data" / "wiki" / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    title = path.stem.replace("-", " ").title()
    listed = "".join(f"  - {src}\n" for src in sources)
    path.write_text(
        f"---\ntitle: {title}\ntags: [{tags}]\n"
        "summary: A summary with more than eight words in it.\n"
        f"updated: 2026-11-01\nsources:\n{listed}---\n\n# {title}\n\n{body}\n"
    )
    return path


def _build(root: Path) -> None:
    """Index, embeddings cache and release as a build over the tree's current pages leaves them."""
    con = duckdb.connect(str(root / "idx.duckdb"))
    index.build_index(con, force=True)
    con.close()
    pages = corpus_pages(root)
    cache = duckdb.connect(str(root / "emb.duckdb"))
    cache.execute(
        "CREATE OR REPLACE TABLE embeddings "
        "(path TEXT PRIMARY KEY, content_hash TEXT, vector BLOB, model_name TEXT)"
    )
    cache.executemany("INSERT INTO embeddings VALUES (?, 'h', NULL, 'none')", [(p,) for p in pages])
    cache.close()
    release = root / "release" / "wiki"
    for old in release.rglob("*.md") if release.is_dir() else []:
        old.unlink()
    for page in (root / "data" / "wiki").rglob("*.md"):
        if "private" in page.relative_to(root).parts:
            continue
        out = release / page.relative_to(root / "data" / "wiki")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page.read_text())


def corpus_pages(root: Path) -> list[str]:
    """What the embedder would cache: public pages that are not tombstones."""
    return [
        str(p)
        for p in sorted((root / "data" / "wiki").rglob("*.md"))
        if "private" not in p.relative_to(root).parts
        and "tombstone" not in p.read_text().split("---")[1]
    ]


@pytest.fixture
def tree(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[tuple[Path, lc.Stores]]:
    wiki = tmp_path / "data" / "wiki"
    courses = tmp_path / "data" / "courses"
    monkeypatch.setattr(corpus, "WIKI_DIR", wiki)
    monkeypatch.setattr(corpus, "PRIVATE_DIR", wiki / "private")
    monkeypatch.setattr(corpus, "COURSES_DIR", courses)
    monkeypatch.setattr(embeddings, "HAS_EMBEDDINGS", False)
    with (
        patch.object(m, "MANIFEST_PATH", tmp_path / "manifest.jsonl"),
        patch.object(m, "REPO_ROOT", tmp_path),
    ):
        for rel in (TAKEN, KEPT):
            path = tmp_path / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"what {rel} says")
        _page(tmp_path, "rag/only.md", [TAKEN], SECRET)
        _page(tmp_path, "rag/both.md", [TAKEN, KEPT], f"From kept. Also: {SECRET}.")
        _page(tmp_path, "rag/other.md", [KEPT], "Nothing to do with it.")
        _page(tmp_path, "private/secret.md", [TAKEN], SECRET)
        lesson = courses / "genai" / "01-mod" / "notes" / "01-a.md"
        lesson.parent.mkdir(parents=True)
        lesson.write_text("---\ntitle: A\nwiki:\n  - only\n---\n\n# A\n\nSee [[Other]].\n")
        m.mark(tmp_path / TAKEN, ["data/wiki/rag/only.md", "data/wiki/rag/both.md"])
        m.mark(tmp_path / KEPT, ["data/wiki/rag/both.md", "data/wiki/rag/other.md"])
        stores = lc.Stores(
            wiki_dir=wiki,
            courses_dir=courses,
            indexes={"index": tmp_path / "idx.duckdb"},
            embeddings_cache=tmp_path / "emb.duckdb",
            release_wiki=tmp_path / "release" / "wiki",
        )
        _build(tmp_path)
        yield tmp_path, stores


def _rows_holding(root: Path, text: str) -> int:
    con = duckdb.connect(str(root / "idx.duckdb"), read_only=True)
    try:
        pages = con.execute("SELECT count(*) FROM pages WHERE content LIKE ?", [f"%{text}%"])
        n = pages.fetchone()[0]  # type: ignore[index]
        sections = con.execute("SELECT count(*) FROM sections WHERE text LIKE ?", [f"%{text}%"])
        return n + sections.fetchone()[0]  # type: ignore[index]
    finally:
        con.close()


def test_trace_lists_every_place_a_source_reaches(tree: tuple[Path, lc.Stores]) -> None:
    root, stores = tree
    t = lc.trace(TAKEN, stores)
    assert (t.state, t.on_disk, t.private_pages) == ("compiled", True, 1)
    only, both = sorted(t.pages, key=lambda p: p.page, reverse=True)
    assert (only.page, only.tombstone, only.other_sources) == ("data/wiki/rag/only.md", False, 0)
    assert (both.page, both.other_sources) == ("data/wiki/rag/both.md", 1)
    for page in (only, both):
        assert page.held_in == [
            "index (pages)",
            "index (sections)",
            "embeddings cache",
            "content release",
        ]
    assert only.lessons == ["genai/01-mod/notes/01-a.md"] and both.lessons == []
    # A source nothing was compiled from reaches nothing.
    assert lc.trace("data/raw/web/never.md", stores).pages == []
    assert _rows_holding(root, SECRET) > 0


def test_withdrawing_alone_changes_nothing_served(tree: tuple[Path, lc.Stores]) -> None:
    root, stores = tree
    lc.withdraw(TAKEN, "author asked")
    t = lc.trace(TAKEN, stores)
    assert t.state == "withdrawn" and t.on_disk  # the raw file stays
    assert t.entry and t.entry["withdrawn_reason"] == "author asked"
    assert len(t.still_served()) == 12  # 2 live pages, 8 holdings, 1 lesson, the private count
    assert _rows_holding(root, SECRET) > 0

    # It is never recompiled, even after an edit, and a re-mark keeps the record.
    (root / TAKEN).write_text("it says something else now")
    assert m.pending(["data/raw"]) == []
    assert m.check(root / TAKEN) == (False, f"withdrawn on {t.entry['withdrawn_at']}")
    m.mark(root / TAKEN, [])
    assert m._load()[TAKEN]["withdrawn_reason"] == "author asked"

    (row,) = s.stale(stores.wiki_dir)
    assert (row.status, row.private_pages) == ("withdrawn", 1)
    assert row.pages == ["data/wiki/rag/both.md", "data/wiki/rag/only.md"]

    lc.withdraw(TAKEN, "", undo=True)
    assert "withdrawn_at" not in m._load()[TAKEN]


def test_the_procedure_leaves_nothing_serving_a_withdrawn_source(
    tree: tuple[Path, lc.Stores], capsys: pytest.CaptureFixture[str]
) -> None:
    root, stores = tree
    lc.withdraw(TAKEN, "author asked")

    # 1. Retire the pages that rest on it alone; rewrite the others without it.
    _page(root, "rag/only.md", [TAKEN], "Retired 2026-12-25. Source withdrawn.", "rag, tombstone")
    _page(root, "private/secret.md", [TAKEN], "Retired 2026-12-25.", "meta, tombstone")
    _page(root, "rag/both.md", [KEPT], "From kept.")
    # 2. Take the link out of the lesson.
    lesson = root / "data" / "courses" / "genai" / "01-mod" / "notes" / "01-a.md"
    lesson.write_text("---\ntitle: A\n---\n\n# A\n\nSee [[Other]].\n")
    # Before the rebuild the stores still hold the old page text.
    assert _rows_holding(root, SECRET) > 0
    assert lc.trace(TAKEN, stores).still_served() != []
    # 3. Rebuild the index, the embeddings and the release.
    _build(root)

    t = lc.trace(TAKEN, stores)
    assert t.still_served() == []
    assert [(p.page, p.tombstone, p.held_in, p.lessons) for p in t.pages] == [
        ("data/wiki/rag/only.md", True, [], [])
    ]
    assert _rows_holding(root, SECRET) == 0
    assert SECRET not in "".join(p.read_text() for p in stores.release_wiki.rglob("*.md"))
    assert s.stale(stores.wiki_dir) == []
    # The page that had a second source is still served, from that source alone.
    assert lc.trace(KEPT, stores).state == "compiled"
    assert _rows_holding(root, "From kept.") > 0

    with patch.object(lc.Stores, "from_settings", classmethod(lambda cls: stores)):
        assert lc.trace_main([TAKEN, "--check"]) == 0
        out = capsys.readouterr()
        assert "withdrawn\t" in out.out and "SERVED" not in out.out
        assert "secret" not in out.out + out.err  # private pages are never named


def test_check_fails_while_served_and_on_an_unreadable_store(
    tree: tuple[Path, lc.Stores], capsys: pytest.CaptureFixture[str]
) -> None:
    root, stores = tree
    with patch.object(lc.Stores, "from_settings", classmethod(lambda cls: stores)):
        assert lc.trace_main([TAKEN, "--check"]) == 1
        assert "SERVED\tdata/wiki/rag/only.md: held in index (pages)" in capsys.readouterr().out
        assert lc.trace_main(["data/raw/web/never.md"]) == 2
        assert lc.withdraw_main([TAKEN]) == 2  # no reason given
    (root / "idx.duckdb").write_text("not a database")
    served = lc.trace(TAKEN, stores).still_served()
    assert "data/wiki/rag/only.md: could not read index (pages)" in served


def test_marking_twice_keeps_the_replaced_entry_under_prior(tmp_path: Path) -> None:
    rel = "data/raw/web/twice.md"
    src = tmp_path / rel
    src.parent.mkdir(parents=True)
    with (
        patch.object(m, "MANIFEST_PATH", tmp_path / "manifest.jsonl"),
        patch.object(m, "REPO_ROOT", tmp_path),
    ):
        src.write_text("first version")
        first_hash = m.file_hash(src)
        m.mark(src, ["data/wiki/rag/a.md"], run_id="run-1")
        src.write_text("second version")
        m.mark(src, ["data/wiki/rag/b.md"], run_id="run-2")
        with m.ManifestSession() as ms:
            src.write_text("third version")
            ms.mark(src, ["data/wiki/rag/c.md"])
        entry = m._load()[rel]
        assert entry["wiki_pages"] == ["data/wiki/rag/c.md"]
        first, second = entry["prior"]
        assert first["hash"] == first_hash
        assert (first["run_id"], first["wiki_pages"]) == ("run-1", ["data/wiki/rag/a.md"])
        assert second["run_id"] == "run-2"
        assert "prior" not in first and "prior" not in second  # flat, not nested

        # `ingest trace` lists them.
        stores = lc.Stores(
            wiki_dir=tmp_path / "wiki",
            courses_dir=tmp_path / "courses",
            indexes={},
            embeddings_cache=tmp_path / "emb.duckdb",
            release_wiki=tmp_path / "release",
        )
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            lc._print(lc.trace(rel, stores))
        assert f"prior\t{first_hash}" in out.getvalue()


def test_prior_keeps_only_the_newest_entries(tmp_path: Path) -> None:
    rel = "data/raw/web/often.md"
    src = tmp_path / rel
    src.parent.mkdir(parents=True)
    with (
        patch.object(m, "MANIFEST_PATH", tmp_path / "manifest.jsonl"),
        patch.object(m, "REPO_ROOT", tmp_path),
    ):
        for i in range(m.PRIOR_KEEP + 3):
            src.write_text(f"version {i}")
            m.mark(src, ["data/wiki/rag/a.md"], run_id=f"run-{i}")
        prior = m._load()[rel]["prior"]
        assert len(prior) == m.PRIOR_KEEP
        # The newest replaced entry is last; the three oldest dropped off.
        assert prior[-1]["run_id"] == f"run-{m.PRIOR_KEEP + 1}"
        assert prior[0]["run_id"] == "run-2"


def test_verbs_are_registered() -> None:
    assert GROUPS["ingest"]["trace"].target == "librarian.ingest.lifecycle:trace_main"
    assert GROUPS["ingest"]["withdraw"].target == "librarian.ingest.lifecycle:withdraw_main"


def _entry(root: Path) -> dict:
    return m._load()[TAKEN]


def test_withdraw_plan_names_retire_and_rebuild(tree: tuple[Path, lc.Stores]) -> None:
    root, stores = tree
    rows = lc.plan(TAKEN, stores.wiki_dir)
    assert [(r.page, r.action) for r in rows] == [
        ("data/wiki/rag/both.md", "rebuild"),
        ("data/wiki/rag/only.md", "retire"),
    ]
    assert "rebuild_pending" not in _entry(root)  # --plan reads only


def test_rebuild_pending_holds_stale_and_check_until_cleared(
    tree: tuple[Path, lc.Stores], capsys: pytest.CaptureFixture[str]
) -> None:
    root, stores = tree
    both = "data/wiki/rag/both.md"
    lc.withdraw(TAKEN, "author asked", wiki_dir=stores.wiki_dir)
    assert _entry(root)["rebuild_pending"] == [both]  # the sole-source page is retired, not rebuilt

    # Retire the sole-source page, drop the source from the shared one: only the marker is left.
    _page(root, "rag/only.md", [TAKEN], "Retired 2026-12-26. Source withdrawn.", "rag, tombstone")
    _page(root, "private/secret.md", [TAKEN], "Retired.", "meta, tombstone")
    _page(root, "rag/both.md", [KEPT], "From kept.")
    lesson = root / "data" / "courses" / "genai" / "01-mod" / "notes" / "01-a.md"
    lesson.write_text("---\ntitle: A\n---\n\n# A\n\nSee [[Other]].\n")
    _build(root)

    # Everything else is clear, yet the page has no reviewer pass: still not done.
    (row,) = s.stale(stores.wiki_dir)
    assert (row.status, row.pages, row.rebuild_pending) == ("withdrawn", [], [both])
    assert lc.trace(TAKEN, stores).still_served() == [
        f"{both}: rebuild pending (no reviewer pass yet)"
    ]
    assert s.main([]) == 1
    capsys.readouterr()
    with patch.object(lc.Stores, "from_settings", classmethod(lambda cls: stores)):
        assert lc.trace_main([TAKEN, "--check"]) == 1
        assert f"SERVED\t{both}: rebuild pending" in capsys.readouterr().out

    # A page that still lists the source cannot be cleared; one that does not, can.
    _page(root, "rag/both.md", [TAKEN, KEPT], "From kept.")
    assert lc.clear_rebuilt(TAKEN, [both], stores.wiki_dir) == (
        [],
        [f"{both}: still lists {TAKEN} in sources"],
    )
    assert lc.clear_rebuilt(TAKEN, ["data/wiki/rag/other.md"], stores.wiki_dir)[0] == []
    _page(root, "rag/both.md", [KEPT], "From kept.")
    assert lc.clear_rebuilt(TAKEN, [both], stores.wiki_dir) == ([both], [])
    assert "rebuild_pending" not in _entry(root)

    assert s.stale(stores.wiki_dir) == []
    assert s.main([]) == 0
    with patch.object(lc.Stores, "from_settings", classmethod(lambda cls: stores)):
        assert lc.trace_main([TAKEN, "--check"]) == 0


def test_rebuild_pending_survives_a_remark_and_clears_on_undo(
    tree: tuple[Path, lc.Stores],
) -> None:
    root, stores = tree
    lc.withdraw(TAKEN, "author asked", wiki_dir=stores.wiki_dir)
    m.mark(root / TAKEN, [])
    assert _entry(root)["rebuild_pending"] == ["data/wiki/rag/both.md"]
    lc.withdraw(TAKEN, "", undo=True)
    assert "rebuild_pending" not in _entry(root)


def test_withdraw_cli_plan_and_cleared(
    tree: tuple[Path, lc.Stores], capsys: pytest.CaptureFixture[str]
) -> None:
    _, stores = tree
    with (
        patch.object(lc.Stores, "from_settings", classmethod(lambda cls: stores)),
        patch.object(lc, "get_settings", lambda: type("S", (), {"wiki_dir": stores.wiki_dir})()),
    ):
        assert lc.withdraw_main([TAKEN, "--plan"]) == 0
        assert capsys.readouterr().out == (
            "rebuild\tdata/wiki/rag/both.md\nretire\tdata/wiki/rag/only.md\n"
        )
        assert lc.withdraw_main([TAKEN, "--reason", "author asked"]) == 0
        capsys.readouterr()
        assert lc.withdraw_main([TAKEN, "--cleared", "data/wiki/rag/both.md"]) == 1
        assert "REFUSED\tdata/wiki/rag/both.md: still lists" in capsys.readouterr().out
