"""Unit tests for librarian/ingest/lint_raw.py — filename convention validation."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest

import librarian.ingest.lint_raw as lint_module
from librarian.ingest.lint_raw import DATE_SLUG_RE, EXEMPT_PREFIXES, check_dir, main

# ---------------------------------------------------------------------------
# DATE_SLUG_RE pattern
# ---------------------------------------------------------------------------


class TestDateSlugRegex:
    def test_valid_date_slug(self) -> None:
        assert DATE_SLUG_RE.match("2026-07-25-my-note.md")

    def test_valid_with_numbers_in_slug(self) -> None:
        assert DATE_SLUG_RE.match("2026-01-01-note-v2.md")

    def test_rejects_uppercase_in_slug(self) -> None:
        assert not DATE_SLUG_RE.match("2026-07-25-My-Note.md")

    def test_rejects_missing_date(self) -> None:
        assert not DATE_SLUG_RE.match("my-note.md")

    def test_rejects_underscores_in_slug(self) -> None:
        assert not DATE_SLUG_RE.match("2026-07-25-my_note.md")

    def test_rejects_invalid_month_00(self) -> None:
        assert not DATE_SLUG_RE.match("2026-00-01-note.md")

    def test_rejects_invalid_month_13(self) -> None:
        assert not DATE_SLUG_RE.match("2026-13-01-note.md")

    def test_rejects_invalid_day_00(self) -> None:
        assert not DATE_SLUG_RE.match("2026-07-00-note.md")

    def test_rejects_invalid_day_32(self) -> None:
        assert not DATE_SLUG_RE.match("2026-07-32-note.md")

    def test_rejects_spaces_in_slug(self) -> None:
        assert not DATE_SLUG_RE.match("2026-07-25-my note.md")

    def test_rejects_non_md_extension(self) -> None:
        assert not DATE_SLUG_RE.match("2026-07-25-note.txt")

    def test_boundary_month_12(self) -> None:
        assert DATE_SLUG_RE.match("2026-12-31-end-of-year.md")

    def test_boundary_month_01(self) -> None:
        assert DATE_SLUG_RE.match("2026-01-01-new-year.md")


# ---------------------------------------------------------------------------
# check_dir()
# ---------------------------------------------------------------------------


class TestCheckDir:
    def test_valid_file_no_error_no_warning(self, tmp_path: Path) -> None:
        raw = tmp_path / "raw"
        raw.mkdir()
        (raw / "2026-07-25-valid-note.md").write_text("content")
        errors: list = []
        warnings: list = []
        with patch.object(lint_module, "ROOT", raw):
            check_dir(raw, errors, warnings)
        assert errors == []
        assert warnings == []

    def test_missing_date_prefix_is_error(self, tmp_path: Path) -> None:
        raw = tmp_path / "raw"
        raw.mkdir()
        (raw / "some-note-without-date.md").write_text("content")
        errors: list = []
        warnings: list = []
        with patch.object(lint_module, "ROOT", raw):
            check_dir(raw, errors, warnings)
        assert len(errors) == 1
        assert "missing YYYY-MM-DD- date prefix" in errors[0][1]

    def test_date_with_uppercase_slug_is_warning(self, tmp_path: Path) -> None:
        raw = tmp_path / "raw"
        raw.mkdir()
        (raw / "2026-07-25-MyNote.md").write_text("content")
        errors: list = []
        warnings: list = []
        with patch.object(lint_module, "ROOT", raw):
            check_dir(raw, errors, warnings)
        assert len(warnings) == 1
        assert "uppercase" in warnings[0][1]

    def test_multiple_files_accumulate(self, tmp_path: Path) -> None:
        raw = tmp_path / "raw"
        raw.mkdir()
        (raw / "2026-01-01-good.md").write_text("ok")
        (raw / "bad-no-date.md").write_text("bad")
        (raw / "2026-07-25-BadCase.md").write_text("warn")
        errors: list = []
        warnings: list = []
        with patch.object(lint_module, "ROOT", raw):
            check_dir(raw, errors, warnings)
        assert len(errors) == 1
        assert len(warnings) == 1

    def test_recursive_scan(self, tmp_path: Path) -> None:
        raw = tmp_path / "raw"
        sub = raw / "sub"
        sub.mkdir(parents=True)
        (sub / "no-date-here.md").write_text("bad")
        errors: list = []
        warnings: list = []
        with patch.object(lint_module, "ROOT", raw):
            check_dir(raw, errors, warnings)
        assert len(errors) == 1


# ---------------------------------------------------------------------------
# main() integration
# ---------------------------------------------------------------------------


class TestMain:
    def test_returns_0_for_clean_dir(self, tmp_path: Path) -> None:
        raw = tmp_path / "raw"
        web = raw / "web"
        web.mkdir(parents=True)
        (web / "2026-07-25-clean-note.md").write_text("content")

        with patch.object(lint_module, "ROOT", raw):
            result = main()

        assert result == 0

    def test_returns_1_for_error_files(self, tmp_path: Path) -> None:
        raw = tmp_path / "raw"
        web = raw / "web"
        web.mkdir(parents=True)
        (web / "bad-no-date.md").write_text("content")

        with patch.object(lint_module, "ROOT", raw):
            result = main()

        assert result == 1

    def test_returns_0_for_warnings_only(self, tmp_path: Path) -> None:
        raw = tmp_path / "raw"
        web = raw / "web"
        web.mkdir(parents=True)
        # Has date prefix but uppercase slug — warning, not error
        (web / "2026-07-25-MyNote.md").write_text("content")

        with patch.object(lint_module, "ROOT", raw):
            result = main()

        assert result == 0

    def test_exempt_dirs_not_checked(self, tmp_path: Path) -> None:
        raw = tmp_path / "raw"
        for exempt in EXEMPT_PREFIXES:
            exempt_dir = raw / exempt
            exempt_dir.mkdir(parents=True)
            (exempt_dir / "no-date-no-problem.md").write_text("content")

        with patch.object(lint_module, "ROOT", raw):
            result = main()

        # No non-exempt directories with errors — should be clean
        assert result == 0

    def test_missing_raw_dir_is_not_an_error(self, tmp_path: Path, capsys) -> None:  # noqa: ANN001
        # A clone has no raw tree: nothing to check, and the message says how to start one.
        nonexistent = tmp_path / "does-not-exist"
        with patch.object(lint_module, "ROOT", nonexistent):
            result = main()
        assert result == 0
        assert "nothing to check" in capsys.readouterr().out

    def test_mixed_exempt_and_non_exempt(self, tmp_path: Path) -> None:
        raw = tmp_path / "raw"
        # Exempt dir with bad file — should be ignored
        repos = raw / "repos"
        repos.mkdir(parents=True)
        (repos / "bad-file.md").write_text("content")
        # Non-exempt dir with clean file
        web = raw / "web"
        web.mkdir(parents=True)
        (web / "2026-07-25-good.md").write_text("content")

        with patch.object(lint_module, "ROOT", raw):
            result = main()

        assert result == 0


# ---------------------------------------------------------------------------
# Output text and loop control (added from the 2026-12-27 manual mutation pass)
# ---------------------------------------------------------------------------

_RULE = "─" * 60


class TestOutput:
    def test_check_dir_records_paths_relative_to_root_with_the_exact_reasons(
        self, tmp_path: Path
    ) -> None:
        raw = tmp_path / "raw"
        (raw / "web").mkdir(parents=True)
        (raw / "web" / "no-date.md").write_text("x")
        (raw / "web" / "2026-07-25-BadCase.md").write_text("x")
        errors: list = []
        warnings: list = []
        with patch.object(lint_module, "ROOT", raw):
            check_dir(raw, errors, warnings)
        assert errors == [(Path("web/no-date.md"), "missing YYYY-MM-DD- date prefix")]
        assert warnings == [
            (
                Path("web/2026-07-25-BadCase.md"),
                "has date prefix but slug contains uppercase or spaces",
            )
        ]

    def test_clean_tree_prints_the_confirmation_and_nothing_else(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        (tmp_path / "web").mkdir()
        (tmp_path / "web" / "2026-07-25-ok.md").write_text("x")
        with patch.object(lint_module, "ROOT", tmp_path):
            assert main() == 0
        assert capsys.readouterr().out == (
            "✓ All raw/ filenames conform to YYYY-MM-DD-slug convention.\n"
        )

    def test_missing_tree_message_is_exact(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        missing = tmp_path / "nope"
        with patch.object(lint_module, "ROOT", missing):
            assert main() == 0
        assert capsys.readouterr().out == (
            f"no raw tree at {missing}: nothing to check. To add a first source, create "
            "a folder for its type under it (e.g. articles/) and save the file there as "
            "YYYY-MM-DD-lowercase-slug.md\n"
        )

    def test_errors_report_lists_each_file_and_the_fix(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        (tmp_path / "web").mkdir()
        (tmp_path / "web" / "bad.md").write_text("x")
        with patch.object(lint_module, "ROOT", tmp_path):
            assert main() == 1
        assert capsys.readouterr().out == (
            f"\n{_RULE}\n"
            "ERRORS (1) — files that will create malformed manifest entries:\n"
            "  ✗ raw/web/bad.md  [missing YYYY-MM-DD- date prefix]\n"
            f"\n{_RULE}\n"
            "Rename these files before running /ingest, or they will be ingested with "
            "malformed manifest keys.\n"
            "Convention: YYYY-MM-DD-lowercase-slug.md  (no uppercase, no spaces, no underscores)\n"
        )

    def test_warnings_only_report_has_no_confirmation_and_no_rename_advice(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        (tmp_path / "web").mkdir()
        (tmp_path / "web" / "2026-07-25-Warn.md").write_text("x")
        with patch.object(lint_module, "ROOT", tmp_path):
            assert main() == 0
        assert capsys.readouterr().out == (
            f"\n{_RULE}\n"
            "WARNINGS (1) — fixable but won't block ingest:\n"
            "  ⚠ raw/web/2026-07-25-Warn.md  [has date prefix but slug contains uppercase or spaces]\n"
        )

    def test_errors_and_warnings_both_print_in_one_run(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        (tmp_path / "web").mkdir()
        (tmp_path / "web" / "bad.md").write_text("x")
        (tmp_path / "web" / "2026-07-25-Warn.md").write_text("x")
        with patch.object(lint_module, "ROOT", tmp_path):
            assert main() == 1
        out = capsys.readouterr().out
        assert out.index("ERRORS (1)") < out.index("WARNINGS (1)") < out.index("Rename these files")


class TestIterationSkips:
    def test_a_loose_file_at_the_root_does_not_stop_the_scan(self, tmp_path: Path) -> None:
        # "a-loose.md" sorts before "web": skipping it must `continue`, not stop the loop.
        (tmp_path / "a-loose.md").write_text("x")
        (tmp_path / "web").mkdir()
        (tmp_path / "web" / "bad.md").write_text("x")
        with patch.object(lint_module, "ROOT", tmp_path):
            assert main() == 1

    def test_an_exempt_dir_does_not_stop_the_scan(self, tmp_path: Path) -> None:
        # "claude-docs" sorts before "web".
        (tmp_path / "claude-docs").mkdir()
        (tmp_path / "claude-docs" / "bad.md").write_text("x")
        (tmp_path / "web").mkdir()
        (tmp_path / "web" / "bad.md").write_text("x")
        with patch.object(lint_module, "ROOT", tmp_path):
            assert main() == 1
