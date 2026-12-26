"""What happens to pages when a source they cite is deleted or changed after compile (#211).

Before this, both went unnoticed where it matters: a changed source showed up in
`ingest pending`, a deleted one was invisible to the manifest, and the pages citing either were
served unchanged. `ingest stale` now names them, and lint blocks on a page with no source left.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from unittest.mock import patch

import pytest

import librarian.ingest.manifest as m
from librarian.ingest import stale as s
from librarian.wiki.lint import dead_sources

FM = (
    "---\ntitle: {title}\ntags: [rag, concept]\n"
    "summary: A summary with more than eight words in it.\n"
    "updated: 2026-11-01\nsources:\n{sources}---\n\n# {title}\n"
)


@pytest.fixture
def tree(tmp_path: Path) -> Iterator[Path]:
    """Three raw sources compiled into four pages, one of them private."""
    with (
        patch.object(m, "MANIFEST_PATH", tmp_path / "manifest.jsonl"),
        patch.object(m, "REPO_ROOT", tmp_path),
    ):
        for name in ("kept.md", "removed.md", "edited.md"):
            path = tmp_path / "data" / "raw" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"what {name} says")
        _page(tmp_path, "rag/only.md", ["data/raw/removed.md"])
        _page(tmp_path, "rag/both.md", ["data/raw/removed.md", "data/raw/kept.md"])
        _page(tmp_path, "rag/drifted.md", ["data/raw/edited.md"])
        _page(tmp_path, "private/secret.md", ["data/raw/removed.md"])
        for name in ("kept.md", "removed.md", "edited.md"):
            m.mark(tmp_path / "data" / "raw" / name, [])
        yield tmp_path


def _page(root: Path, rel: str, sources: list[str]) -> None:
    path = root / "data" / "wiki" / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    listed = "".join(f"  - {src}\n" for src in sources)
    path.write_text(FM.format(title=path.stem.title(), sources=listed))


def test_nothing_is_stale_straight_after_compile(tree: Path) -> None:
    wiki = tree / "data" / "wiki"
    assert s.stale(wiki) == []
    assert dead_sources(wiki, tree) == []


def test_a_deleted_and_a_changed_source_are_reported_with_their_pages(tree: Path) -> None:
    wiki = tree / "data" / "wiki"
    (tree / "data" / "raw" / "removed.md").unlink()
    (tree / "data" / "raw" / "edited.md").write_text("it says something else now")

    # The gap: the manifest alone does not see the deletion, only the edit.
    assert m.pending(["data/raw"]) == [("changed", "data/raw/edited.md")]

    deleted, changed = s.stale(wiki)
    assert (deleted.status, deleted.source) == ("deleted", "data/raw/removed.md")
    assert deleted.pages == ["data/wiki/rag/both.md", "data/wiki/rag/only.md"]
    assert deleted.unsupported == ["data/wiki/rag/only.md"]  # `both` still has kept.md
    assert deleted.private_pages == 1  # counted, never named
    assert (changed.status, changed.source) == ("changed", "data/raw/edited.md")
    assert changed.pages == ["data/wiki/rag/drifted.md"] and changed.unsupported == []

    # Lint: a warning per dead entry, and a blocker on the page with nothing left to re-read.
    assert [(f.severity, f.page, f.message) for f in dead_sources(wiki, tree)] == [
        ("WARN", "rag/both.md", "source not on disk: data/raw/removed.md"),
        ("WARN", "rag/only.md", "source not on disk: data/raw/removed.md"),
        ("BLOCKER", "rag/only.md", "unsupported: no `sources:` entry is left on disk"),
    ]


def test_cli_exits_1_while_a_deleted_source_is_cited_and_forget_clears_it(
    tree: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    wiki = tree / "data" / "wiki"
    (tree / "data" / "raw" / "removed.md").unlink()
    with patch.object(s, "WIKI_DIR", wiki):
        assert s.main([]) == 1
        out = capsys.readouterr()
        assert "deleted\tdata/raw/removed.md" in out.out and "(+1 private)" in out.out
        assert "UNSUPPORTED: data/wiki/rag/only.md" in out.out
        assert "secret" not in out.out + out.err

        # Still cited: --forget must not drop the entry.
        assert s.forget(wiki) == []

        # The pages are dealt with (re-sourced or retired): the entry can go.
        _page(tree, "rag/only.md", ["data/raw/kept.md"])
        _page(tree, "rag/both.md", ["data/raw/kept.md"])
        _page(tree, "private/secret.md", ["data/raw/kept.md"])
        assert s.main(["--forget"]) == 0
        assert "forgot\tdata/raw/removed.md" in capsys.readouterr().out
    assert "data/raw/removed.md" not in m._load()
    assert s.stale(wiki) == [] and dead_sources(wiki, tree) == []


def test_lint_says_nothing_without_a_raw_tree(tmp_path: Path) -> None:
    """A clone or a host has no raw tree; every source would look dead there."""
    _page(tmp_path, "rag/only.md", ["data/raw/removed.md"])
    assert dead_sources(tmp_path / "data" / "wiki", tmp_path) == []


def test_lint_does_not_judge_a_raw_tree_the_wiki_was_not_compiled_from(tmp_path: Path) -> None:
    """A clone whose owner added one source of their own: one note, not a blocker per page."""
    raw = tmp_path / "data" / "raw"
    for n in range(5):
        _page(tmp_path, f"rag/p{n}.md", [f"{raw.relative_to(tmp_path)}/theirs-{n}.md"])
    mine = raw / "articles" / "2026-12-26-mine.md"
    mine.parent.mkdir(parents=True)
    mine.write_text("a first source")
    _page(tmp_path, "rag/mine.md", [str(mine.relative_to(tmp_path))])

    found = dead_sources(tmp_path / "data" / "wiki", tmp_path)
    assert [(f.severity, f.page) for f in found] == [("NOTE", "raw tree")]
    assert "1 of the 6 local" in found[0].message

    # With half or more of the named paths on disk it is the owner's tree, and it is judged.
    for n in range(2):
        (raw / f"theirs-{n}.md").write_text("x")
    found = dead_sources(tmp_path / "data" / "wiki", tmp_path)
    assert sorted({f.severity for f in found}) == ["BLOCKER", "WARN"]
    assert len([f for f in found if f.severity == "BLOCKER"]) == 3
