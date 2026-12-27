#!/usr/bin/env python3
"""Tests for citegraph's reading lists, the figure-yield report and the nightly run's limit check."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import citegraph
import extract
import figures
import potw

LIB = Path(__file__).parent / "nightly-lib.sh"


def run_lib(call, *args):
    return subprocess.run(
        ["bash", "-c", f'source "{LIB}"; {call} "$@"', "bash", *args],
        capture_output=True,
        text=True,
    )


class ReadingList(unittest.TestCase):
    def test_a_listed_work_is_not_a_seed(self):
        text = f"cited 2301.11111\n{citegraph.ORIGINS_START}\n| 2301.22222 |\n{citegraph.ORIGINS_END}\nafter\n"
        stripped = citegraph.strip_origins(text)
        self.assertIn("2301.11111", stripped)
        self.assertNotIn("2301.22222", stripped)
        self.assertIn("after", stripped)

    def test_only_an_integrated_row_reads_as_read(self):
        work = {"in_repo": "a/sources/x.pdf"}
        self.assertTrue(
            citegraph.read_state(work, {"a/sources/x.pdf": "integrated"}, "a").startswith("read ")
        )
        self.assertTrue(
            citegraph.read_state(work, {"a/sources/x.pdf": "filed"}, "a").startswith("held, unread")
        )
        self.assertTrue(citegraph.read_state(work, {}, "a").startswith("held, unread"))

    def test_a_work_we_lack_says_not_held(self):
        with mock.patch.object(
            citegraph, "availability", return_value=("→ arXiv", "https://arxiv.org/abs/1")
        ):
            self.assertTrue(citegraph.read_state({"in_repo": None}, {}, "a").startswith("not held"))


class ParseYear(unittest.TestCase):
    MD = (
        "## Top AI Papers of the Week (January 5 - January 11) - 2026\n"
        "| **Paper** | **Links** |\n"
        "| ------------- | ------------- |\n"
        "| 1) **Set Cover** - Search cost grows as O(2^|D|) in the worst case, "
        "so pruning matters. | [Paper](https://arxiv.org/abs/2601.00001), "
        "[Tweet](https://x.com/a/status/1) |\n"
        "| 2) **Plain Row** - An ordinary blurb. | [Paper](https://arxiv.org/abs/2601.00002) |\n"
    )

    def test_a_pipe_inside_the_blurb_does_not_cut_it(self):
        rows = list(potw.parse_year(self.MD, "2026"))
        self.assertEqual(
            [r["blurb"] for r in rows],
            [
                "Search cost grows as O(2^|D|) in the worst case, so pruning matters.",
                "An ordinary blurb.",
            ],
        )
        self.assertEqual([r["arxiv"] for r in rows], ["2601.00001", "2601.00002"])


class FigureYield(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        for p in (
            mock.patch.object(potw, "REPO", self.repo),
            mock.patch.object(potw, "NOTES", self.repo),
            mock.patch.object(
                potw, "PILLARS", {"rag": "gen/rag", "ml-systems": "de", "data-systems": "de"}
            ),
        ):
            p.start()
            self.addCleanup(p.stop)

    def write(self, path, text=""):
        full = self.repo / path
        full.parent.mkdir(parents=True, exist_ok=True)
        full.write_text(text, encoding="utf-8")

    def rows(self, home, n):
        return [
            {"key": f"{home}{i}", "status": "integrated", "pillar": home, "local_pdf": "x.pdf"}
            for i in range(n)
        ]

    def test_counts_kept_and_embedded_per_home(self):
        self.write("gen/rag/sources/images/a.png")
        self.write("gen/rag/sources/images/b.png")
        self.write("gen/rag/sources/images/notes.txt")
        self.write(
            "gen/rag/notes/01.md", "![a](../sources/images/a.png)\n![web](https://x/y.png)\n"
        )
        got = figures.figure_yield(self.rows("rag", 4), home="rag")[0]
        self.assertEqual(
            (got["readings"], got["kept"], got["embedded"], got["per_100"]), (4, 2, 1, 25.0)
        )

    def test_flags_a_big_home_with_almost_no_figures(self):
        low = figures.figure_yield(self.rows("rag", figures.LOW_YIELD_MIN_READINGS), home="rag")[0]
        self.assertTrue(low["low"])
        small = figures.figure_yield(
            self.rows("rag", figures.LOW_YIELD_MIN_READINGS - 1), home="rag"
        )[0]
        self.assertFalse(small["low"])

    def test_homes_sharing_a_folder_share_a_line(self):
        rows = (
            self.rows("ml-systems", 1)
            + self.rows("data-systems", 2)
            + [{"key": "q", "status": "queued", "pillar": "ml-systems", "local_pdf": "x.pdf"}]
        )
        got = figures.figure_yield(rows, home="data-systems")
        self.assertEqual([(y["folder"], y["readings"]) for y in got], [("de", 3)])


class NightlyLimit(unittest.TestCase):
    def hit(self, status, out):
        return run_lib("limit_hit", str(status), out).returncode == 0

    def test_real_limit_line_counts_whatever_the_exit(self):
        line = "You've hit your session limit · resets 11:10am (Europe/Berlin)"
        self.assertTrue(self.hit(1, line))
        self.assertTrue(self.hit(0, f"partial work\n{line}"))

    def test_a_summary_that_mentions_limits_is_not_one(self):
        self.assertFalse(
            self.hit(0, "Integrated a paper on rate limit handling; usage limit tiers explained.")
        )

    def test_other_failures_are_not_a_limit(self):
        self.assertFalse(self.hit(1, "Not logged in"))
        self.assertTrue(self.hit(1, "API Error: rate limit"))

    def test_stop_hour(self):
        self.assertEqual(run_lib("past_stop", "08", "8").returncode, 0)
        self.assertEqual(run_lib("past_stop", "07", "8").returncode, 1)
        self.assertEqual(run_lib("past_stop", "23", "8").returncode, 1)  # started before midnight
        self.assertEqual(run_lib("past_stop", "10", "24").returncode, 1)

    def test_scripts_parse(self):
        for name in ("papers-nightly.sh", "nightly-lib.sh"):
            result = subprocess.run(
                ["bash", "-n", str(LIB.parent / name)], capture_output=True, text=True
            )
            self.assertEqual(result.returncode, 0, result.stderr)


def run_phase(phase, helper_exit):
    """Run one phase function of papers-nightly.sh with its helpers stubbed to exit `helper_exit`."""
    text = (LIB.parent / "papers-nightly.sh").read_text()
    start, end = text.index("helper_failed() {"), text.index("ingestion() {")
    stubs = (
        f"python3() {{ return {helper_exit}; }}\n"
        "uv() { return 1; }\n"
        "stop_now() { return 1; }\n"
        "session() { echo SESSION; }\n"
        "LIBRARIAN=/nonexistent\n"
    )
    return subprocess.run(
        ["bash", "-c", stubs + text[start:end] + f"\n{phase}"],
        capture_output=True,
        text=True,
        timeout=20,
    )


class NightlyHelperFailure(unittest.TestCase):
    def test_a_failed_helper_is_logged_not_read_as_nothing_ready(self):
        for phase in ("chapters", "papers 1", "extractions", "wiki"):
            with self.subTest(phase=phase):
                out = run_phase(phase, 1).stdout
                self.assertIn("helper failed (exit 1)", out)
                self.assertNotIn("nothing ready", out)
                self.assertNotIn("nothing left", out)
                self.assertNotIn("nothing pending", out)
                self.assertNotIn("SESSION", out)


def session_argv(env=None):
    """The argv papers-nightly.sh's session() passes to `claude`, one argument per line."""
    text = (LIB.parent / "papers-nightly.sh").read_text()
    start, end = text.index("WIKI_DENY=("), text.index("stop_now() {")
    stubs = (
        "claude() { printf '%s\\n' \"$@\"; }\n"
        "limit_hit() { return 1; }\n"
        "REPO=/tmp PROMPT_TAIL=tail\n"
    )
    result = subprocess.run(
        ["bash", "-c", stubs + text[start:end] + "\nsession LABEL prompt /tmp"],
        capture_output=True,
        text=True,
        timeout=20,
        env={"PATH": os.environ["PATH"], **(env or {})},
    )
    return result.stdout.splitlines()


def flag_value(argv, flag):
    return argv[argv.index(flag) + 1] if flag in argv else None


class NightlySessionBounds(unittest.TestCase):
    def test_every_session_is_bounded_in_turns_and_dollars(self):
        argv = session_argv()
        self.assertEqual(flag_value(argv, "--max-turns"), "150")
        self.assertEqual(flag_value(argv, "--max-budget-usd"), "10")
        # Before --disallowedTools, which takes every argument after it as a tool pattern.
        self.assertLess(argv.index("--max-budget-usd"), argv.index("--disallowedTools"))

    def test_each_bound_has_its_own_override(self):
        argv = session_argv({"NIGHTLY_MAX_TURNS": "40", "NIGHTLY_MAX_BUDGET_USD": "2.5"})
        self.assertEqual(flag_value(argv, "--max-turns"), "40")
        self.assertEqual(flag_value(argv, "--max-budget-usd"), "2.5")


class LinkFetch(unittest.TestCase):
    def test_a_fetch_that_fails_leaves_the_row_queued(self):
        with (
            mock.patch.object(potw, "http_get", side_effect=TimeoutError("timed out")),
            self.assertRaises(TimeoutError),
        ):
            potw.fetch_link_pdf({"key": "k", "url": "https://example.org/report", "pillar": "x"})

    def test_a_page_that_is_not_a_pdf_is_link_only(self):
        with mock.patch.object(potw, "http_get", return_value=b"<html>"):
            self.assertIsNone(
                potw.fetch_link_pdf({"key": "k", "url": "https://example.org/page", "pillar": "x"})
            )


class ExtractionLoad(unittest.TestCase):
    def test_a_corrupt_extraction_reads_as_missing(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(extract, "EXTRACTIONS", Path(d)):
            extract.path_for("k").write_text("{not json")
            self.assertIsNone(extract.load("k"))


if __name__ == "__main__":
    unittest.main()
