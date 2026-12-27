"""Claim support: sampling, pairing, the cache and the report, with a stub judge (no API call)."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import anthropic
import httpx
import pytest

from librarian.wiki import claim_support as cs
from librarian.wiki.stats import CLAIM_SUPPORT_FILE, read_claim_support, render_claim_support

SUPPORTED = (
    "Reciprocal rank fusion merges the ranked lists of several retrievers by summing "
    "the reciprocal of each document's rank, so no score calibration is needed."
)
INVENTED = (
    "The method was first deployed on a lunar rover in 1969 where it reduced fuel "
    "consumption by forty percent across every mission that followed."
)


def _page(
    wiki: Path, rel: str, body: str, sources: list[str], tags: str = "[rag, concept]"
) -> None:
    path = wiki / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    listed = "".join(f"\n  - {s}" for s in sources)
    path.write_text(
        f"---\ntitle: {path.stem}\ntags: {tags}\nsummary: s\nupdated: 2026-12-01\n"
        f"sources:{listed}\n---\n\n# {path.stem}\n\n{body}\n\n## See Also\n\n"
        "- [[Some Other Page With A Long Enough Title To Pass The Word Floor If Counted]]\n"
    )


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    raw = tmp_path / "data" / "raw" / "web"
    raw.mkdir(parents=True)
    (raw / "rrf.md").write_text(
        "# RRF\n\nUnrelated opening about something else entirely.\n\n"
        "Reciprocal rank fusion merges ranked lists from several retrievers by summing the "
        "reciprocal of each document's rank. It needs no score calibration.\n"
    )
    wiki = tmp_path / "data" / "wiki"
    _page(wiki, "rag/rrf.md", f"{SUPPORTED}\n\n{INVENTED}\n\nShort label.", ["data/raw/web/rrf.md"])
    _page(wiki, "rag/no-raw.md", SUPPORTED, ["evals/golden.json"])
    _page(wiki, "rag/gone.md", SUPPORTED, ["data/raw/web/rrf.md"], tags="[rag, tombstone]")
    _page(wiki, "private/secret.md", SUPPORTED, ["data/raw/web/rrf.md"])
    return tmp_path


def test_paragraphs_drop_headings_code_tables_and_see_also() -> None:
    body = (
        f"# Title\n\n{SUPPORTED}\n\n```python\nprint('a long line of code that has many words in it "
        f"to pass the floor easily')\n```\n\n| a | b |\n|---|---|\n\n## See Also\n\n{INVENTED}\n"
    )
    assert cs.paragraphs(body) == [SUPPORTED]


def test_sample_takes_only_public_live_pages_with_a_readable_raw_source(repo: Path) -> None:
    pages = cs.sample_pages(repo / "data" / "wiki", repo, 30)
    assert [p.rel for p in pages] == ["rag/rrf.md"]


def test_sample_is_the_same_on_every_run_and_respects_the_count(repo: Path) -> None:
    wiki = repo / "data" / "wiki"
    for n in range(6):
        _page(wiki, f"rag/p{n}.md", SUPPORTED, ["data/raw/web/rrf.md"])
    first = [p.rel for p in cs.sample_pages(wiki, repo, 3)]
    assert len(first) == 3
    assert first == [p.rel for p in cs.sample_pages(wiki, repo, 3)]
    assert first != sorted(first) or first != ["rag/p0.md", "rag/p1.md", "rag/p2.md"]


def test_a_source_path_outside_data_raw_is_ignored(repo: Path) -> None:
    (repo / "outside.md").write_text("text")
    _page(repo / "data" / "wiki", "rag/esc.md", SUPPORTED, ["data/raw/../../outside.md"])
    assert [p.rel for p in cs.sample_pages(repo / "data" / "wiki", repo, 30)] == ["rag/rrf.md"]


def test_best_sections_picks_the_overlapping_section() -> None:
    candidates = ["cats and dogs and birds", "reciprocal rank fusion sums ranks", "weather today"]
    assert cs.best_sections(SUPPORTED, candidates, top=1) == candidates[1]


def test_scores_are_cached_and_a_second_run_judges_nothing(repo: Path) -> None:
    wiki, telemetry = repo / "data" / "wiki", repo / "telemetry"
    page = cs.sample_pages(wiki, repo, 30)[0]
    pairs = cs.pairs_for(page, repo)
    assert [p.paragraph for p in pairs] == [SUPPORTED, INVENTED]
    calls: list[str] = []

    def judge(paragraph: str, excerpts: str) -> int:
        calls.append(paragraph)
        assert "Reciprocal rank fusion" in excerpts
        return 2 if paragraph == SUPPORTED else 0

    scores, judged, failed = cs.score_pairs(pairs, judge, "m", telemetry)
    assert (judged, failed, len(calls)) == (2, 0, 2)
    _, judged_again, _ = cs.score_pairs(pairs, judge, "m", telemetry)
    assert (judged_again, len(calls)) == (0, 2)
    # Hashes and scores only: no page text reaches the cache
    cache = (telemetry / cs.CACHE_FILE).read_text()
    assert "Reciprocal" not in cache and "lunar" not in cache
    # A different judge model is a different key
    _, judged_other, _ = cs.score_pairs(pairs, judge, "other", telemetry)
    assert judged_other == 2

    report = cs.build_report([page], pairs, scores, "m", date(2026, 12, 27))
    assert report["scores"] == {"0": 1, "1": 0, "2": 1}
    assert report["unsupported_share"] == 0.5
    assert [row["page"] for row in report["unsupported"]] == ["rag/rrf.md"]


def test_a_failed_judgement_is_counted_and_not_cached(repo: Path) -> None:
    page = cs.sample_pages(repo / "data" / "wiki", repo, 30)[0]
    pairs = cs.pairs_for(page, repo)

    def judge(paragraph: str, excerpts: str) -> int:
        if paragraph == INVENTED:
            raise ValueError("judge stopped with refusal")
        return 2

    scores, judged, failed = cs.score_pairs(pairs, judge, "m", repo / "telemetry")
    assert (judged, failed) == (1, 1)
    report = cs.build_report([page], pairs, scores, "m", date(2026, 12, 27))
    assert (report["paragraphs"], report["unscored"]) == (1, 1)


def test_a_refused_request_stops_the_run_and_writes_no_report(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    calls: list[str] = []

    def judge(paragraph: str, excerpts: str) -> int:
        calls.append(paragraph)
        response = httpx.Response(400, request=httpx.Request("POST", "https://example.invalid"))
        raise anthropic.BadRequestError(
            "credit balance is too low",
            response=response,  # pyright: ignore[reportArgumentType]  (SDK types name httpx2)
            body=None,
        )

    settings = SimpleNamespace(anthropic_api_key="k", anthropic_model="m")
    monkeypatch.setattr(cs, "make_judge", lambda client, model: judge)
    monkeypatch.setattr(cs, "WORKERS", 1)
    monkeypatch.setattr(cs, "get_settings", lambda: settings)
    telemetry = repo / "telemetry"
    argv = ["--wiki-dir", str(repo / "data" / "wiki"), "--repo-root", str(repo)]
    assert cs.main([*argv, "--telemetry-dir", str(telemetry)]) == 2
    assert len(calls) == 1
    assert "credit balance is too low" in capsys.readouterr().err
    assert not (telemetry / CLAIM_SUPPORT_FILE).exists()


def test_the_session_judge_needs_no_api_key_and_keeps_its_own_cache_label(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = SimpleNamespace(anthropic_api_key="", anthropic_model="api-model")
    monkeypatch.setattr(cs, "get_settings", lambda: settings)
    monkeypatch.setattr(cs, "make_session_judge", lambda model: lambda paragraph, excerpts: 2)
    telemetry = repo / "telemetry"
    argv = ["--wiki-dir", str(repo / "data" / "wiki"), "--repo-root", str(repo)]
    assert cs.main([*argv, "--telemetry-dir", str(telemetry), "--judge", "session"]) == 0
    rows = [json.loads(line) for line in (telemetry / cs.CACHE_FILE).read_text().splitlines()]
    assert {row["model"] for row in rows} == {"session:default"}
    assert json.loads((telemetry / CLAIM_SUPPORT_FILE).read_text())["model"] == "session:default"


def test_dry_run_calls_no_model_and_writes_nothing(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    telemetry = repo / "telemetry"
    code = cs.main(
        [
            "--wiki-dir",
            str(repo / "data" / "wiki"),
            "--repo-root",
            str(repo),
            "--telemetry-dir",
            str(telemetry),
            "--model",
            "m",
            "--dry-run",
        ]
    )
    assert code == 0
    assert "1 pages, 2 paragraphs, 2 to judge" in capsys.readouterr().out
    assert not telemetry.exists()


def test_stats_line_reads_the_report(tmp_path: Path) -> None:
    assert read_claim_support(tmp_path) is None
    report = {
        "date": "2026-12-27",
        "pages": 30,
        "paragraphs": 200,
        "scores": {"0": 30, "1": 50, "2": 120},
        "unsupported_share": 0.15,
    }
    (tmp_path / CLAIM_SUPPORT_FILE).write_text(json.dumps(report))
    line = render_claim_support(read_claim_support(tmp_path) or {})
    assert "15.0%" in line and "30 of 200" in line
