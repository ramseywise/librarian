"""`librarian courses check fences`: marked python fences are rerun and compared with the text block after them."""

from __future__ import annotations

from pathlib import Path

import pytest

from librarian.courses.checks import run_fences

FENCE = "```"


def make_note(tmp_path: Path, info: str, printed: str, name: str = "n.md") -> Path:
    path = tmp_path / "course" / "notes" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"# T\n\n{FENCE}{info}\nprint(2 + 3)\nprint('done')\n{FENCE}\n\n"
        f"{FENCE}text\n{printed}{FENCE}\n",
        encoding="utf-8",
    )
    return path


def test_wrong_number_fails_and_names_file_and_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = make_note(tmp_path, "python run", "6\ndone\n")
    assert run_fences.main([str(path)]) == 1
    out = capsys.readouterr().out
    assert f"{path.name}:3:" in out or f"{path.as_posix()}:3:" in out
    assert "differs" in out


def test_corrected_number_passes(tmp_path: Path) -> None:
    path = make_note(tmp_path, "python run", "5   \ndone\n\n")  # trailing whitespace is ignored
    assert run_fences.main([str(path)]) == 0


def test_nocompare_skips_comparison(tmp_path: Path) -> None:
    path = make_note(tmp_path, "python run nocompare", "999\n")
    assert run_fences.main([str(path)]) == 0


def test_unmarked_fence_is_ignored(tmp_path: Path) -> None:
    path = make_note(tmp_path, "python", "999\n")
    assert run_fences.main([str(path)]) == 0


def test_missing_text_block_nonzero_exit_and_timeout(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "n.md"
    path.write_text(f"{FENCE}python run\nprint(1)\n{FENCE}\n", encoding="utf-8")
    assert run_fences.main([str(path)]) == 1
    assert "no ```text block" in capsys.readouterr().out

    path.write_text(f"{FENCE}python run\nraise SystemExit(3)\n{FENCE}\n", encoding="utf-8")
    assert run_fences.main([str(path)]) == 1
    assert "exit code 3" in capsys.readouterr().out

    path.write_text(f"{FENCE}python run\nwhile True: pass\n{FENCE}\n", encoding="utf-8")
    assert run_fences.main([str(path), "--timeout", "1"]) == 1
    assert "timed out" in capsys.readouterr().out
