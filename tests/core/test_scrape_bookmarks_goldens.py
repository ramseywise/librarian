"""Frozen-page goldens for `scrape_bookmarks._extract_content`.

Seven pages from the 2026-12-18 bookmark captures (reduced copies: scripts, styles, images and
tracking removed) plus one hand-written page for the structures none of them has (table,
blockquote, nested list, `main-nav` class). Output must equal the golden byte for byte. A change
to a golden is made with `scripts/regenerate_page_goldens.py`, never by the tests, and the diff is
reviewed by hand.
"""

from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path

import pytest

from librarian.ingest.scrape_bookmarks import _extract_content

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "tests" / "fixtures" / "real_pages"
SCRIPT = ROOT / "scripts" / "regenerate_page_goldens.py"
PAGES: dict[str, dict[str, str]] = json.loads((FIXTURES / "manifest.json").read_text())["pages"]


def _html(entry: dict[str, str]) -> bytes:
    raw = (FIXTURES / entry["file"]).read_bytes()
    return gzip.decompress(raw) if entry["file"].endswith(".gz") else raw


def _render(html: bytes) -> str:
    title, body = _extract_content(html.decode("utf-8"))
    return f"# {title}\n\n{body}\n"


def _first_divergence(actual: str, golden: str) -> str:
    a, g = actual.splitlines(), golden.splitlines()
    for i, (x, y) in enumerate(zip(a, g, strict=False), start=1):
        if x != y:
            return f"line {i}\n  got:    {x[:120]!r}\n  golden: {y[:120]!r}"
    return f"line {min(len(a), len(g)) + 1}: got {len(a)} lines, golden {len(g)}"


def test_there_are_six_to_eight_pages() -> None:
    assert 6 <= len(PAGES) <= 8


@pytest.mark.parametrize("name", sorted(PAGES))
def test_fixture_hash_matches(name: str) -> None:
    assert hashlib.sha256(_html(PAGES[name])).hexdigest() == PAGES[name]["sha256"]


@pytest.mark.parametrize("name", sorted(PAGES))
def test_output_equals_golden(name: str) -> None:
    golden = (FIXTURES / f"{name}.golden.md").read_text(encoding="utf-8")
    actual = _render(_html(PAGES[name]))
    assert actual == golden, f"{name} diverges at {_first_divergence(actual, golden)}"


def test_table_and_short_elements_survive() -> None:
    golden = (FIXTURES / "synthetic-structures.golden.md").read_text(encoding="utf-8")
    assert "| Model | Context | Notes |" in golden
    assert "| Small | 8k | Fast \\| cheap |" in golden
    assert "## Run it on three words" in golden
    assert "## Setup" in golden
    assert "Pin versions" in golden


def test_blockquote_paragraph_and_nested_items_appear_once() -> None:
    golden = (FIXTURES / "synthetic-structures.golden.md").read_text(encoding="utf-8")
    assert golden.count("A quoted paragraph") == 1
    assert golden.count("Check stderr") == 1
    assert "Short." not in golden  # the 20-character floor still applies to <p>
    assert "Footer text" not in golden


def test_regenerate_script_is_the_only_golden_writer() -> None:
    """The regenerate script refuses to run in CI and leaves the goldens untouched."""
    spec = importlib.util.spec_from_file_location("regenerate_page_goldens", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    before = {p: p.read_bytes() for p in FIXTURES.glob("*.golden.md")}
    old = os.environ.get("CI")
    os.environ["CI"] = "true"
    try:
        assert module.main() == 1
    finally:
        if old is None:
            del os.environ["CI"]
        else:
            os.environ["CI"] = old
    assert before == {p: p.read_bytes() for p in FIXTURES.glob("*.golden.md")}
