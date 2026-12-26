"""scripts/check_release_ancestry.py: `latest` never moves to a commit that is not a descendant."""

from __future__ import annotations

import importlib.util
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location(
    "check_release_ancestry", ROOT / "scripts" / "check_release_ancestry.py"
)
assert _spec and _spec.loader
guard = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(guard)


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), "-c", "user.email=t@t", "-c", "user.name=t", *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


@pytest.fixture
def repo(tmp_path: Path) -> tuple[Path, list[str]]:
    _git(tmp_path, "init", "-q", "-b", "main")
    shas = []
    for i in range(3):
        (tmp_path / "f").write_text(str(i))
        _git(tmp_path, "add", "f")
        _git(tmp_path, "commit", "-q", "-m", f"c{i}")
        shas.append(_git(tmp_path, "rev-parse", "HEAD"))
    return tmp_path, shas


def _name(sha: str) -> str:
    return f"content-{sha[:12]}"


def test_older_current_passes(repo: tuple[Path, list[str]]) -> None:
    path, (old, _mid, new) = repo
    assert guard.main(["--current", _name(old), "--publishing", new, "--repo", str(path)]) == 0


def test_same_commit_passes(repo: tuple[Path, list[str]]) -> None:
    path, (_old, _mid, new) = repo
    assert guard.main(["--current", _name(new), "--publishing", new, "--repo", str(path)]) == 0


def test_newer_current_is_refused(repo: tuple[Path, list[str]]) -> None:
    path, (old, _mid, new) = repo
    argv = ["--current", _name(new), "--publishing", old, "--repo", str(path)]
    assert guard.main(argv) == 1
    assert guard.main([*argv, "--force"]) == 0


def test_diverged_current_is_refused(repo: tuple[Path, list[str]]) -> None:
    path, (old, mid, _new) = repo
    _git(path, "checkout", "-q", "-b", "side", old)
    (path / "g").write_text("x")
    _git(path, "add", "g")
    _git(path, "commit", "-q", "-m", "side")
    side = _git(path, "rev-parse", "HEAD")
    assert guard.main(["--current", _name(side), "--publishing", mid, "--repo", str(path)]) == 1


def test_unknown_commit_is_refused(repo: tuple[Path, list[str]]) -> None:
    path, (_old, _mid, new) = repo
    argv = ["--current", "content-" + "ab" * 6, "--publishing", new, "--repo", str(path)]
    assert guard.main(argv) == 1


def test_empty_latest_is_the_first_release(repo: tuple[Path, list[str]]) -> None:
    path, (_old, _mid, new) = repo
    assert guard.main(["--current", "", "--publishing", new, "--repo", str(path)]) == 0


def test_junk_latest_is_refused(repo: tuple[Path, list[str]]) -> None:
    path, (_old, _mid, new) = repo
    assert guard.main(["--current=--upload-pack=x", "--publishing", new, "--repo", str(path)]) == 1
