"""Commit-aware indexing: the commit and dirty flag are recorded per repo, an unchanged clean
checkout is not walked again, and the API reports whether an index is stale."""

from __future__ import annotations

import subprocess
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from librarian.tools.codemap import api, client
from librarian.tools.codemap import db as codemap_db
from librarian.tools.codemap.indexer import RepoConfig, git_state, index_repo

pytestmark = pytest.mark.unit


def _git(root: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t", *args],
        check=True,
        capture_output=True,
    )


@pytest.fixture()
def git_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    root = tmp_path / "repo"
    root.mkdir()
    (root / "a.py").write_text("def a():\n    return 1\n")
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "one")
    monkeypatch.setattr(codemap_db, "DB_PATH", tmp_path / "idx.duckdb")
    yield root


def _row(con: object) -> tuple:
    return con.execute(  # type: ignore[attr-defined]
        "SELECT indexed_commit, indexed_dirty FROM repos WHERE repo_id = 'r'"
    ).fetchone()


def test_git_state_reports_commit_and_dirty(git_repo: Path, tmp_path: Path) -> None:
    head, dirty = git_state(git_repo)
    assert head and len(head) == 40 and dirty is False
    (git_repo / "new.py").write_text("x = 1\n")
    assert git_state(git_repo) == (head, True)  # untracked counts: the indexer would read it
    assert git_state(tmp_path / "nope") == (None, None)


def test_index_records_commit_and_skips_an_unchanged_clean_repo(git_repo: Path) -> None:
    con = codemap_db.get_con()
    repo = RepoConfig("r", git_repo)
    first = index_repo(con, repo)
    assert first["parsed"] == 1
    assert _row(con) == (git_state(git_repo)[0], False)

    again = index_repo(con, repo)
    assert again["up_to_date"] is True and again["parsed"] == 0 and again["skipped"] == 1

    forced = index_repo(con, repo, force=True)
    assert "up_to_date" not in forced and forced["skipped"] == 1
    con.close()


def test_a_new_commit_or_a_dirty_tree_is_walked_again(git_repo: Path) -> None:
    con = codemap_db.get_con()
    repo = RepoConfig("r", git_repo)
    index_repo(con, repo)

    (git_repo / "a.py").write_text("def a():\n    return 2\n")
    dirty = index_repo(con, repo)  # dirty: always walked
    assert dirty["parsed"] == 1
    head = git_state(git_repo)[0]
    assert _row(con) == (head, True)

    _git(git_repo, "commit", "-aqm", "two")
    clean = index_repo(con, repo)  # recorded dirty, so not skipped even though content is current
    assert "up_to_date" not in clean and clean["parsed"] == 0
    assert _row(con) == (git_state(git_repo)[0], False)
    assert index_repo(con, repo)["up_to_date"] is True
    con.close()


def test_a_parse_error_records_no_commit_so_the_repo_is_retried(git_repo: Path) -> None:
    (git_repo / "b.py").write_bytes(b"def ok():\n    pass\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "b")
    con = codemap_db.get_con()
    repo = RepoConfig("r", git_repo)
    from librarian.tools.codemap import parser

    original = parser.parse_file

    def flaky(path: str):  # noqa: ANN202
        if path.endswith("b.py"):
            raise ValueError("boom")
        return original(path)

    parser.parse_file = flaky  # type: ignore[assignment]
    try:
        assert index_repo(con, repo)["errors"] == 1
    finally:
        parser.parse_file = original  # type: ignore[assignment]
    assert _row(con) == (None, None)
    assert "up_to_date" not in index_repo(con, repo)
    con.close()


def test_a_non_git_directory_is_never_skipped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(codemap_db, "DB_PATH", tmp_path / "idx.duckdb")
    root = tmp_path / "plain"
    root.mkdir()
    (root / "a.py").write_text("def a():\n    pass\n")
    con = codemap_db.get_con()
    repo = RepoConfig("r", root)
    index_repo(con, repo)
    assert _row(con) == (None, None)
    assert "up_to_date" not in index_repo(con, repo)
    con.close()


def test_api_list_repos_reports_commit_and_staleness(
    git_repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    con = codemap_db.get_con()
    index_repo(con, RepoConfig("r", git_repo))
    con.close()
    http = TestClient(api.app, client=("127.0.0.1", 5000))

    [row] = http.get("/api/repos").json()
    assert row["indexed_commit"] == git_state(git_repo)[0]
    assert row["indexed_dirty"] is False and row["stale"] is False

    _git(git_repo, "commit", "-q", "--allow-empty", "-m", "moved")
    assert http.get("/api/repos").json()[0]["stale"] is True


def test_list_repos_tool_output_names_the_commit_and_marks_stale() -> None:
    line = client._commit_note(
        {"indexed_commit": "abcdef0123456789", "indexed_dirty": True, "stale": True}
    )
    assert " at abcdef0123+dirty" in line and "STALE" in line
    assert (
        client._commit_note({"indexed_commit": "abcdef0123456789", "stale": False})
        == " at abcdef0123"
    )
    assert client._commit_note({}) == ""  # an index from before commits were recorded
