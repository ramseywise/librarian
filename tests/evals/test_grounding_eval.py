"""Grounding eval: metric math, abstention, the report-only gate, dry run, golden file.

Every client is the conftest FakeAnthropic. No test calls the Anthropic API.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from evals import run_grounding_eval as rge
from evals.run_grounding_eval import GroundingQuestion, run_grounding_eval
from librarian.retrieval import corpus, embeddings

PAGE = "---\ntitle: {t}\ntags: [rag]\nsummary: s\nupdated: 2026-07-20\n---\n\n# {t}\n\n{b}\n"
BODY = "Split a page at its headings, so each chunk keeps one topic and its heading."


@pytest.fixture()
def wiki(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    wiki_dir = tmp_path / "wiki"
    (wiki_dir / "rag").mkdir(parents=True)
    (wiki_dir / "private").mkdir()
    for name in ("chunking", "reranking", "other"):
        (wiki_dir / "rag" / f"{name}.md").write_text(PAGE.format(t=name.title(), b=BODY))
    monkeypatch.setattr(corpus, "WIKI_DIR", wiki_dir)
    monkeypatch.setattr(corpus, "PRIVATE_DIR", wiki_dir / "private")
    monkeypatch.setattr(corpus, "DB_PATH", tmp_path / ".idx.duckdb")
    monkeypatch.setattr(embeddings, "HAS_EMBEDDINGS", False)
    return wiki_dir


@pytest.mark.unit
async def test_metrics_over_grounded_ungrounded_abstaining_and_invented_answers(
    wiki: Path, fake_anthropic: type, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    t = fake_anthropic
    client = t(
        turns=[
            # q1: reads and cites the expected page; the claim is in the page
            t.tool_turn(("read_page", {"page_id": "chunking"})),
            t.text_turn("Split pages at their headings to keep one topic [page:chunking]."),
            # q2: reads one page, cites it (claim not in the page) and one it never read
            t.tool_turn(("read_page", {"page_id": "other"})),
            t.text_turn(
                "Windows of 512 tokens always win [page:other] and rerank after [page:reranking]."
            ),
            # q3 (unanswerable): abstains
            t.text_turn("The wiki does not cover this."),
            # q4 (unanswerable): cites a page anyway
            t.tool_turn(("read_page", {"page_id": "other"})),
            t.text_turn("Tighten every bolt to five newton metres [page:other]."),
        ]
    )
    qs = [
        GroundingQuestion("q1", "one?", ["chunking"]),
        GroundingQuestion("q2", "two?", ["reranking"]),
        GroundingQuestion("q3", "none?", []),
        GroundingQuestion("q4", "none2?", []),
    ]
    report = await run_grounding_eval(qs, client=client, model="claude-sonnet-5-5")
    r1, r2, r3, r4 = report.results
    assert r1.expected_cited is True and not r1.ungrounded
    assert r2.ungrounded == ["reranking"] and r2.expected_cited is True
    assert r3.cited == [] and r3.expected_cited is None
    assert r4.cited == ["other"] and not r4.answerable

    s = report.summary()
    assert (s["n"], s["n_answerable"], s["n_unanswerable"], s["n_citing"]) == (4, 2, 2, 3)
    assert s["all_citations_read"] == pytest.approx(2 / 3)  # q1 and q4 of the three citing
    assert s["ungrounded_citations"] == pytest.approx(1 / 4) and s["n_citations"] == 4
    assert s["abstention"] == 0.5
    assert s["expected_page_cited"] == 1.0
    # Pairs on read pages: q1 found, q2's [page:other] and q4's not.
    assert s["n_support_checked"] == 3 and s["claim_support"] == pytest.approx(1 / 3)
    assert s["n_judged"] == 0 and client.create_calls == []
    assert "Abstention" in str(report)

    lines = (corpus.LOGS_DIR / "agent.jsonl").read_text().splitlines()
    assert {json.loads(x)["source"] for x in lines} == {"eval"}

    # The baseline keeps counts and page ids, never the answer text.
    dataset = tmp_path / "golden.json"
    dataset.write_text("{}")
    monkeypatch.setattr(rge, "BASELINES", tmp_path / "baselines")
    saved = rge.save_baseline(report, model="m", dataset=dataset, reviewed=False).read_text()
    assert json.loads(saved)["summary"]["abstention"] == 0.5
    assert "newton" not in saved and "512 tokens" not in saved


@pytest.mark.unit
async def test_errored_runs_are_counted_and_excluded_not_scored_as_abstentions(
    wiki: Path, fake_anthropic: type
) -> None:
    client = fake_anthropic()
    client.raise_on_stream = RuntimeError("529 overloaded")
    qs = [GroundingQuestion("a", "one?", ["chunking"]), GroundingQuestion("u", "none?", [])]
    report = await run_grounding_eval(qs, client=client, model="claude-sonnet-5-5")
    assert all(r.errored for r in report.results)
    s = report.summary()
    assert s["n_errored"] == 2 and s["n"] == 0
    assert s["abstention"] is None and s["all_citations_read"] is None  # not 1.0
    assert "Errored (excluded)  : 2" in str(report)
    failure = rge.errored_failure(s)
    assert failure is not None and "2 of 2" in failure


@pytest.mark.unit
async def test_a_question_that_raises_is_errored_and_the_run_goes_on(
    monkeypatch: pytest.MonkeyPatch, fake_anthropic: type
) -> None:
    from librarian.agent import loop as agent

    async def boom(*a: object, **k: object):  # noqa: ANN202
        raise RuntimeError("judge 429")
        yield {}

    monkeypatch.setattr(agent, "run_agent_stream", boom)
    qs = [GroundingQuestion("a", "one?", ["chunking"])]
    report = await run_grounding_eval(qs, client=fake_anthropic(), model="m")
    assert report.results[0].errored
    assert rge.errored_failure({"n": 19, "n_errored": 1}) is None  # under the share


def _scripted_stream(outcomes: dict[str, str]):  # noqa: ANN202
    """A run_agent_stream stand-in: each question ends in `ok`, `refused` or `failed`."""
    from librarian.agent import events

    async def stream(question: str, **_: object):  # noqa: ANN202
        outcome = outcomes[question]
        if outcome == "refused":
            yield events.token(events.REFUSED)
        elif outcome == "failed":
            yield events.token(events.FAILED)
        else:
            yield events.token("An answer.")
        yield {"type": "grounding", "pages_read": [], "cited": [], "ungrounded": []}

    return stream


async def _run(monkeypatch: pytest.MonkeyPatch, fake_anthropic: type, outcomes: list[str]):  # noqa: ANN202
    from librarian.agent import loop as agent

    questions = {f"q{i}?": outcome for i, outcome in enumerate(outcomes)}
    monkeypatch.setattr(agent, "run_agent_stream", _scripted_stream(questions))
    qs = [GroundingQuestion(q.rstrip("?"), q, []) for q in questions]
    return await run_grounding_eval(qs, client=fake_anthropic(), model="m")


@pytest.mark.unit
async def test_refusals_above_the_share_with_no_errors_do_not_fail_the_run(
    monkeypatch: pytest.MonkeyPatch, fake_anthropic: type
) -> None:
    report = await _run(monkeypatch, fake_anthropic, ["refused"] * 3 + ["ok"] * 7)
    assert [r.refused for r in report.results] == [True] * 3 + [False] * 7
    assert not any(r.errored for r in report.results)
    s = report.summary()
    assert (s["n_refused"], s["n_errored"], s["n"]) == (3, 0, 7)
    # A refusal is not an abstention: the 7 answers abstained, the 3 refusals are not scored.
    assert s["abstention"] == 1.0 and s["n_unanswerable"] == 7
    assert rge.errored_failure(s) is None  # 30% refused, 0% errored
    assert "Refused (excluded)  : 3" in str(report)


@pytest.mark.unit
async def test_errors_above_the_share_fail_the_run_and_refusals_are_not_errors(
    monkeypatch: pytest.MonkeyPatch, fake_anthropic: type
) -> None:
    report = await _run(monkeypatch, fake_anthropic, ["failed"] * 2 + ["refused"] * 3 + ["ok"] * 5)
    s = report.summary()
    assert (s["n_errored"], s["n_refused"], s["n"]) == (2, 3, 5)
    failure = rge.errored_failure(s)
    assert failure is not None and "2 of 10" in failure


@pytest.mark.unit
def test_summary_of_a_run_with_no_citations_has_no_rates() -> None:
    s = rge.GroundingReport([]).summary()
    assert s["all_citations_read"] is None and s["abstention"] is None
    assert s["claim_support"] is None and s["cost_usd"] is None


@pytest.mark.unit
def test_gate_is_report_only_until_a_threshold_is_set() -> None:
    # As shipped: no threshold, so nothing can fail.
    assert rge.report_only() and set(rge.THRESHOLDS.values()) == {None}
    bad = {"all_citations_read": 0.0, "ungrounded_citations": 1.0, "abstention": 0.0}
    assert rge.gate_failures(bad) == []

    floors = {"all_citations_read": 0.9, "ungrounded_citations": 0.1, "abstention": None}
    assert not rge.report_only(floors)
    failures = rge.gate_failures(bad, floors)
    assert len(failures) == 2
    assert any("below the floor" in f for f in failures)
    assert any("above the ceiling" in f for f in failures)
    # A metric with no value this run is not a failure.
    assert rge.gate_failures({"all_citations_read": None}, floors) == []


@pytest.mark.unit
def test_dry_run_builds_no_client_and_prints_a_cost(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    import anthropic

    def boom(*a: object, **k: object) -> None:
        raise AssertionError("dry run must not build a client")

    monkeypatch.setattr(anthropic, "AsyncAnthropic", boom)
    assert rge.main(["--dry-run", "--limit", "2", "--model", "claude-sonnet-5-5"]) == 0
    out = capsys.readouterr().out
    assert "DRY RUN" in out and "Would run 2 questions" in out and "typical" in out

    est = rge.estimate_cost(10, "claude-sonnet-5-5")
    assert est["typical"] is not None and est["typical"] < est["ceiling"]
    assert rge.estimate_cost(1, "no-such-model") == {"typical": None, "ceiling": None}


@pytest.mark.unit
def test_golden_file_is_public_only_and_has_unanswerable_questions() -> None:
    questions, reviewed = rge.load_golden()
    assert reviewed is True  # accepted from the agent review sheet, 2026-12-26 (#215)
    assert all(q.reviewed for q in questions)
    assert len({q.id for q in questions}) == len(questions)
    assert sum(not q.answerable for q in questions) >= 1
    assert sum(q.answerable for q in questions) >= 5
    # Every expected page is one public wiki page; nothing is seeded from private/.
    for q in questions:
        for page_id in q.expected_pages:
            matches = list(corpus.WIKI_DIR.rglob(f"{page_id}.md"))
            assert len(matches) == 1, page_id
            assert not corpus.is_private(matches[0]), q.id


@pytest.mark.unit
def test_lost_support_cases_name_a_public_page_that_is_still_unsupported() -> None:
    """#211: a question whose only page lost its source expects no citation.

    The case is only true while lint still reports the page as unsupported, so this fails
    (on a machine with the raw tree) the day the page gets a real source and the case must go.
    """
    from librarian.wiki.lint import dead_sources

    raw = json.loads(rge.DEFAULT_DATASET.read_text(encoding="utf-8"))
    cases = [q for q in raw["questions"] if q.get("unsupported_pages")]
    if not cases:  # ground-14 was dropped in the #215 review (it contradicted chat-21)
        return
    root = corpus.WIKI_DIR.parent.parent
    unsupported = {
        Path(f.page).stem for f in dead_sources(corpus.WIKI_DIR, root) if f.severity == "BLOCKER"
    }
    has_raw = (root / "data" / "raw").is_dir()
    for q in cases:
        assert q["expected_pages"] == [] and q["why_unanswerable"]
        for page_id in q["unsupported_pages"]:
            matches = list(corpus.WIKI_DIR.rglob(f"{page_id}.md"))
            assert len(matches) == 1, page_id
            assert not corpus.is_private(matches[0]), q["id"]
            if has_raw:
                assert page_id in unsupported, f"{page_id} has a source again: drop {q['id']}"


@pytest.mark.unit
async def test_trials_run_each_question_n_times_with_the_trial_index(
    monkeypatch: pytest.MonkeyPatch, fake_anthropic: type
) -> None:
    from librarian.agent import loop as agent

    monkeypatch.setattr(agent, "run_agent_stream", _scripted_stream({"q0?": "ok", "q1?": "ok"}))
    qs = [GroundingQuestion("q0", "q0?", []), GroundingQuestion("q1", "q1?", [])]
    report = await run_grounding_eval(qs, client=fake_anthropic(), model="m", trials=3)
    assert [(r.id, r.trial) for r in report.results] == [
        (q, t) for t in range(3) for q in ("q0", "q1")
    ]
    s = report.summary()
    assert s["n"] == 6 and s["trials"] == 3 and s["n_not_run"] == 0 and s["stopped"] is None
    assert report.per_question_mean()["q0"]["trials"] == 3


@pytest.mark.unit
async def test_default_is_one_trial() -> None:
    assert rge.GroundingReport([]).summary()["trials"] == 1


@pytest.mark.unit
async def test_run_stops_after_consecutive_failures_and_keeps_what_it_has(
    monkeypatch: pytest.MonkeyPatch, fake_anthropic: type
) -> None:
    # ok, fail, fail, ok resets the streak; then three failures in a row stop the run.
    report = await _run_with(
        monkeypatch, fake_anthropic, ["ok", "failed", "failed", "ok"] + ["failed"] * 3 + ["ok"] * 3
    )
    assert len(report.results) == 7 and report.stopped is not None
    s = report.summary()
    assert s["n_not_run"] == 3 and s["n_errored"] == 5 and "3 provider failures" in s["stopped"]


@pytest.mark.unit
async def test_stop_rule_off_with_zero(
    monkeypatch: pytest.MonkeyPatch, fake_anthropic: type
) -> None:
    report = await _run_with(monkeypatch, fake_anthropic, ["failed"] * 5, max_failures=0)
    assert len(report.results) == 5 and report.stopped is None


async def _run_with(  # noqa: ANN202
    monkeypatch: pytest.MonkeyPatch,
    fake_anthropic: type,
    outcomes: list[str],
    max_failures: int = 3,
):
    from librarian.agent import loop as agent

    questions = {f"q{i}?": outcome for i, outcome in enumerate(outcomes)}
    monkeypatch.setattr(agent, "run_agent_stream", _scripted_stream(questions))
    qs = [GroundingQuestion(q.rstrip("?"), q, []) for q in questions]
    return await run_grounding_eval(
        qs, client=fake_anthropic(), model="m", max_consecutive_failures=max_failures
    )


@pytest.mark.unit
def test_main_saves_a_stopped_run_and_exits_non_zero(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    import anthropic

    from librarian.agent import events
    from librarian.agent import loop as agent

    async def failing(*a: object, **k: object):  # noqa: ANN202
        yield events.token(events.FAILED)

    monkeypatch.setattr(agent, "run_agent_stream", failing)
    monkeypatch.setattr(anthropic, "AsyncAnthropic", lambda *a, **k: object())
    monkeypatch.setattr(rge, "BASELINES", tmp_path)
    code = rge.main(["--limit", "6", "--max-consecutive-failures", "2"])
    assert code == 1
    out = capsys.readouterr().out
    assert "stopped after 2 provider failures" in out
    saved = json.loads(next(tmp_path.glob("grounding-*.json")).read_text())
    assert len(saved["per_question"]) == 2 and saved["summary"]["n_not_run"] == 4
