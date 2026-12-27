"""The external link probe's pure parts: extraction, de-dupe, host counts, ignore list. No network."""

from __future__ import annotations

from pathlib import Path

from librarian.courses.checks import link_probe as lp


def test_extract_urls_markdown_and_bare() -> None:
    text = (
        "See [paper](https://arxiv.org/abs/1706.03762) and <https://example.net/a>.\n"
        "Bare: http://docs.python.org/3/library/re.html, then more.\n"
        "Wiki [x](https://en.wikipedia.org/wiki/Foo_(bar)) end (https://a.io/p)."
    )
    assert lp.extract_urls(text) == [
        "https://arxiv.org/abs/1706.03762",
        "https://example.net/a",
        "http://docs.python.org/3/library/re.html",
        "https://en.wikipedia.org/wiki/Foo_(bar)",
        "https://a.io/p",
    ]


def test_extract_drops_anchor_and_non_http() -> None:
    assert lp.extract_urls("[a](https://x.org/p#sec) [b](ftp://x.org) [c](../rel.md)") == [
        "https://x.org/p"
    ]


def test_host_of_lowercases_and_drops_port() -> None:
    assert lp.host_of("https://Docs.Python.org:443/3/") == "docs.python.org"


def test_ignore_list_matches_host_and_subdomains() -> None:
    assert lp.is_ignored("https://leetcode.com/problems/two-sum/")
    assert lp.is_ignored("https://www.leetcode.com/x")
    assert not lp.is_ignored("https://notleetcode.com/x")
    assert lp.is_ignored("https://doi.org/10.1/x")  # rate-limited on the first run
    assert lp.is_ignored("http://a.test/x") and lp.is_ignored("https://help.harbour.example/x")
    assert not lp.is_ignored("https://github.com/x/y")


def test_collect_dedupes_counts_hosts_and_skips_private(tmp_path: Path) -> None:
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "one.md").write_text(
        "[p](https://arxiv.org/abs/1) [q](https://arxiv.org/abs/2) https://github.com/x/y\n"
        "https://leetcode.com/problems/a/ https://arxiv.org/abs/1\n",
        encoding="utf-8",
    )
    (tmp_path / "two.md").write_text("[p](https://arxiv.org/abs/1)\n", encoding="utf-8")
    (tmp_path / "a" / "private").mkdir()
    (tmp_path / "a" / "private" / "hidden.md").write_text(
        "https://secret.example.io/x", encoding="utf-8"
    )
    (tmp_path / "private").mkdir()
    (tmp_path / "private" / "top.md").write_text("https://secret2.example.io/x", encoding="utf-8")

    inv = lp.collect(tmp_path)

    assert inv.files_scanned == 2
    assert inv.total_links == 6
    assert len(inv.unique_urls) == 4
    assert inv.link_counts["https://arxiv.org/abs/1"] == 3
    assert inv.files["https://arxiv.org/abs/1"] == {"a/one.md", "two.md"}
    assert inv.arxiv_links() == 4
    hosts = inv.host_links()
    assert hosts["arxiv.org"] == 4 and hosts["github.com"] == 1 and hosts["leetcode.com"] == 1
    assert all("secret" not in h for h in hosts)
    # the ignore list removes leetcode from what is probed, not from the counts
    assert "https://leetcode.com/problems/a/" not in inv.probeable()
    assert len(inv.probeable()) == 3


def test_render_counts_only_has_no_probe_section(tmp_path: Path) -> None:
    (tmp_path / "n.md").write_text(
        "https://arxiv.org/abs/1 https://github.com/a/b", encoding="utf-8"
    )
    report = lp.render(lp.collect(tmp_path), None)
    assert "total http(s) links: 2" in report
    assert "arXiv links: 1" in report
    assert "## Probe" not in report


def test_classify_and_dead_vs_blocked() -> None:
    assert lp.classify(200) == "2xx" and lp.classify(301) == "3xx"
    assert (
        lp.classify(None, "timeout") == "timeout" and lp.classify(None, "ConnectError") == "error"
    )
    gone = lp.Result("u", 404, "4xx")
    limited = lp.Result("u", 429, "4xx")
    botted = lp.Result("u", 403, "4xx")
    down = lp.Result("u", 503, "5xx")
    assert lp.is_dead(gone) and lp.is_dead(down)
    assert not lp.is_dead(limited) and not lp.is_dead(botted)
    assert lp.is_blocked(limited) and lp.is_blocked(botted) and not lp.is_blocked(gone)
