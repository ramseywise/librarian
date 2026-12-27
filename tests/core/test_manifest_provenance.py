"""Manifest provenance: hash, date, pages and run id per raw file; old entries still load."""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path
from unittest.mock import patch

import pytest

import librarian.ingest.manifest as m


@pytest.fixture
def mf(tmp_path: Path) -> Iterator[Path]:
    with (
        patch.object(m, "MANIFEST_PATH", tmp_path / "manifest.jsonl"),
        patch.object(m, "REPO_ROOT", tmp_path),
    ):
        yield tmp_path


def _raw(root: Path, name: str, text: str = "hello") -> Path:
    path = root / "data" / "raw" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def test_session_marks_share_one_run_id_and_record_hash_pages(mf: Path) -> None:
    a, b = _raw(mf, "a.md"), _raw(mf, "b.md", "other")
    with m.ManifestSession() as ms:
        ms.mark(a, ["data/wiki/rag/p.md"])
        ms.mark(b, ["data/wiki/rag/p.md", "data/wiki/rag/q.md"])
        run = ms.run_id
    rows = {e["path"]: e for e in m._load().values()}
    assert rows["data/raw/a.md"]["run_id"] == rows["data/raw/b.md"]["run_id"] == run
    assert rows["data/raw/a.md"]["hash"] == m.file_hash(a)
    assert rows["data/raw/b.md"]["wiki_pages"] == ["data/wiki/rag/p.md", "data/wiki/rag/q.md"]
    assert m.new_run_id() != m.new_run_id()


def test_provenance_answers_which_version_which_run(mf: Path) -> None:
    a = _raw(mf, "a.md")
    m.mark(a, ["data/wiki/rag/p.md"], run_id="run-1")
    (row,) = m.provenance("data/wiki/rag/p.md")
    assert row == {
        "path": "data/raw/a.md",
        "hash": m.file_hash(a),
        "ingested_at": row["ingested_at"],
        "run_id": "run-1",
    }
    assert m.provenance("data/wiki/rag/none.md") == []


def test_old_entries_load_without_run_id_and_are_not_rewritten(mf: Path) -> None:
    a = _raw(mf, "a.md")
    old = {"path": "data/raw/a.md", "hash": m.file_hash(a), "ingested_at": "2026-01-01"}
    older = {
        "path": "data/raw/c.md",
        "hash": "sha256:0",
        "ingested": "2026-02-02",
        "wiki_pages": [],
    }
    (mf / "manifest.jsonl").write_text(json.dumps(old) + "\n" + json.dumps(older) + "\n")
    before = (mf / "manifest.jsonl").read_text()
    assert m.check(a) == (False, "already ingested on 2026-01-01 (unchanged)")
    _raw(mf, "c.md")  # hash differs from the stored one: the reason must still render
    needs, reason = m.check(mf / "data" / "raw" / "c.md")
    assert needs and "2026-02-02" in reason
    assert m.field_coverage() == {
        "entries": 2,
        "hash": 2,
        "wiki_pages": 1,
        "wiki_pages_non_empty": 0,
        "run_id": 0,
    }
    assert (mf / "manifest.jsonl").read_text() == before


def test_migrate_keys_renames_the_old_date_key_and_invents_no_run_id(
    mf: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    current = {"path": "data/raw/a.md", "hash": "sha256:1", "ingested_at": "2026-01-01"}
    old = {"path": "data/raw/c.md", "hash": "sha256:0", "ingested": "2026-02-02", "wiki_pages": []}
    (mf / "manifest.jsonl").write_text(json.dumps(current) + "\n" + json.dumps(old) + "\n")
    before = (mf / "manifest.jsonl").read_text()

    assert m.main(["migrate-keys", "--dry-run"]) == 0
    assert "would rename `ingested` to `ingested_at` in 1 entries" in capsys.readouterr().out
    assert (mf / "manifest.jsonl").read_text() == before

    assert m.migrate_keys() == ["data/raw/c.md"]
    rows = m._load()
    assert rows["data/raw/a.md"] == current
    assert list(rows["data/raw/c.md"].items()) == [
        ("path", "data/raw/c.md"),
        ("hash", "sha256:0"),
        ("ingested_at", "2026-02-02"),
        ("wiki_pages", []),
    ]
    assert m.field_coverage()["run_id"] == 0
    assert m.migrate_keys() == []  # idempotent


def test_cli_provenance_and_fields(mf: Path, capsys: pytest.CaptureFixture[str]) -> None:
    a = _raw(mf, "a.md")
    m.mark(a, ["data/wiki/rag/p.md"], run_id="run-9")
    assert m.main(["provenance", "data/wiki/rag/p.md"]) == 0
    assert "run-9" in capsys.readouterr().out
    assert m.main(["provenance", "data/wiki/rag/zzz.md"]) == 1
    assert m.main(["fields"]) == 0
    assert "run_id\t1" in capsys.readouterr().out
