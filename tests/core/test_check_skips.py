"""scripts/check_skips.py: a skip outside the known list fails, and so does a stale list line."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("check_skips", ROOT / "scripts" / "check_skips.py")
assert _spec and _spec.loader
cs = importlib.util.module_from_spec(_spec)
# dataclasses resolves the module through sys.modules while the class body runs.
import sys  # noqa: E402

sys.modules["check_skips"] = cs
_spec.loader.exec_module(cs)

REPORT = """<?xml version="1.0" encoding="utf-8"?>
<testsuites><testsuite name="pytest" tests="6" skipped="4">
  <testcase classname="tests.api.test_chat" name="test_ok" time="0.1"/>
  <testcase classname="tests.core.test_lab" name="test_limits" time="0.0">
    <skipped type="pytest.skip" message="needs a Docker daemon and the lab image">t.py:9: needs</skipped>
  </testcase>
  <testcase classname="" name="tests.retrieval.test_embed" time="0.0">
    <skipped type="pytest.skip" message="could not import 'sentence_transformers':
      No module named 'sentence_transformers'">t.py:3</skipped>
  </testcase>
  <testcase classname="" name="tests.slides.test_deck" time="0.0">
    <skipped type="pytest.skip" message="collection skipped">('/r/tests/slides/test_deck.py', 20, "Skipped: could not import 'pptx': No module named 'pptx'")</skipped>
  </testcase>
  <testcase classname="tests.core.test_x" name="test_known_bug" time="0.0">
    <skipped type="pytest.xfail" message="tracked in #1"/>
  </testcase>
  <testcase classname="tests.core.test_y" name="test_fails" time="0.0"><failure message="boom"/></testcase>
</testsuite></testsuites>
"""


def _files(tmp_path: Path, known: str, report: str = REPORT) -> tuple[Path, Path]:
    report_path, known_path = tmp_path / "report.xml", tmp_path / "known_skips.txt"
    report_path.write_text(report)
    known_path.write_text(known)
    return report_path, known_path


def _main(tmp_path: Path, known: str, report: str = REPORT) -> int:
    report_path, known_path = _files(tmp_path, known, report)
    return cs.main([str(report_path), "--known", str(known_path)])


def test_reads_skips_and_leaves_out_xfail(tmp_path: Path) -> None:
    report_path, _ = _files(tmp_path, "")
    skips, total = cs.read_skips(report_path)
    assert total == 6
    assert [s.test_id for s in skips] == [
        "tests.core.test_lab::test_limits",
        "tests.retrieval.test_embed",
        "tests.slides.test_deck",
    ]
    # A module skipped at collection carries its reason in the text, not the message.
    assert skips[2].reason == "could not import 'pptx': No module named 'pptx'"
    # A reason that wraps over lines is one line, so a pattern can match across the break.
    assert skips[1].reason == (
        "could not import 'sentence_transformers': No module named 'sentence_transformers'"
    )


def test_every_skip_known_passes(tmp_path: Path) -> None:
    known = "# header\n\ntests\\.core\\.test_lab:: # no Docker on this runner\ncould not import 'sentence_transformers'\ncould not import 'pptx'\n"
    assert _main(tmp_path, known) == 0


def test_an_unknown_skip_fails(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert _main(tmp_path, "tests\\.core\\.test_lab::\ncould not import 'pptx'\n") == 1
    err = capsys.readouterr().err
    assert "unknown skip: tests.retrieval.test_embed | could not import" in err
    assert "test_lab" not in err


def test_a_list_line_that_matches_nothing_fails(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    known = (
        "tests\\.core\\.test_lab::\nsentence_transformers|pptx\ntests\\.gone::test_removed # old\n"
    )
    assert _main(tmp_path, known) == 1
    assert "known_skips.txt:3: matches no skip" in capsys.readouterr().err


def test_an_empty_report_is_an_error_not_a_pass(tmp_path: Path) -> None:
    assert _main(tmp_path, "", "<testsuites><testsuite tests='0'/></testsuites>") == 2


def test_a_bad_pattern_or_missing_file_is_an_error(tmp_path: Path) -> None:
    assert _main(tmp_path, "tests\\.core\\.(unclosed\n") == 2
    assert cs.main([str(tmp_path / "absent.xml")]) == 2


def test_list_mode_prints_and_passes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    report_path, known_path = _files(tmp_path, "")
    assert cs.main([str(report_path), "--known", str(known_path), "--list"]) == 0
    assert capsys.readouterr().out.count("\n") == 3


def test_the_repo_list_parses() -> None:
    """The tracked list is valid; whether it is complete is what the `test-extras` job checks."""
    assert cs.read_known(cs.DEFAULT_KNOWN)
