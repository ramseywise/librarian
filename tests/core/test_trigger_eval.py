"""The skill trigger eval: reading a set, classifying tool calls, scoring. No model is called."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from pathlib import Path

import pytest

from librarian.jobs import trigger_eval as te

REPO = Path(__file__).resolve().parents[2]


def _write(root: Path, skill: str, rows: object) -> None:
    path = root / te.SKILLS_DIR / skill / te.EVAL_FILE
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(rows), encoding="utf-8")


def test_classify_fired_and_first_tool() -> None:
    skill_call = ("Skill", {"skill": "ingest"})
    assert te.classify([skill_call], "ingest") == {
        "fired": True,
        "first_tool_ok": True,
        "first_tool": "Skill",
    }
    late = te.classify([("Read", {"file_path": "x"}), skill_call], "ingest")
    assert late["fired"]
    assert not late["first_tool_ok"]
    assert late["first_tool"] == "Read"
    assert not te.classify([("Skill", {"skill": "lint"})], "ingest")["fired"]
    assert te.classify([("Skill", {"skill": "plugin:ingest"})], "ingest")["fired"]
    assert te.classify([], "ingest") == {"fired": False, "first_tool_ok": False, "first_tool": None}


def test_load_queries_refuses_a_slash_command_and_a_bad_row(tmp_path: Path) -> None:
    _write(tmp_path, "a", [{"query": "/a now", "should_trigger": True}])
    with pytest.raises(ValueError, match="slash command"):
        te.load_queries("a", tmp_path)
    _write(tmp_path, "b", [{"query": "do b", "should_trigger": "yes"}])
    with pytest.raises(ValueError, match="entry 1"):
        te.load_queries("b", tmp_path)
    with pytest.raises(ValueError, match="no trigger set"):
        te.load_queries("c", tmp_path)


def test_score_counts_misses_and_wrong_fires() -> None:
    rows = [
        {"query": "q1", "should_trigger": True},
        {"query": "q2", "should_trigger": True},
        {"query": "q3", "should_trigger": False},
    ]
    results = [
        {"fired": True, "first_tool_ok": False},
        {"fired": False, "first_tool_ok": False},
        {"fired": True, "first_tool_ok": True},
    ]
    summary = te.score("s", rows, results)
    assert (summary["fired"], summary["should_fire"], summary["first_tool_ok"]) == (1, 2, 0)
    assert summary["wrong_fires"] == 1
    assert summary["missed"] == ["q2"]


def test_options_allow_no_tool_and_one_turn(tmp_path: Path) -> None:
    options = te.build_options(tmp_path, None)
    assert options["allowed_tools"] == []
    assert options["permission_mode"] == "dontAsk"
    assert options["max_turns"] == 1
    assert "model" not in options
    assert te.build_options(tmp_path, "m")["model"] == "m"


def test_dry_run_lists_queries_and_calls_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    _write(tmp_path, "a", [{"query": "do a", "should_trigger": True}])
    monkeypatch.setattr(te, "tool_calls", lambda *a: pytest.fail("called the model"))
    assert te.main(["a", "--dry-run", "--root", str(tmp_path)]) == 0
    assert "a: [fire] do a" in capsys.readouterr().out
    assert te.main(["missing", "--dry-run", "--root", str(tmp_path)]) == 2


@pytest.mark.parametrize("skill", ["curriculum", "ingest", "write-chapter"])
def test_repo_trigger_sets_have_six_phrasings(skill: str) -> None:
    """Six that should start the skill, and three neighbours' requests that should not."""
    rows = te.load_queries(skill, REPO)
    assert sum(r["should_trigger"] for r in rows) == 6
    assert sum(not r["should_trigger"] for r in rows) == 3


def test_tool_calls_keeps_the_calls_seen_before_the_turn_limit(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """A turn that asks for a tool ends the one-turn run with an error; the call still counts."""
    import asyncio

    sdk = pytest.importorskip("claude_agent_sdk")

    def fake_query(subtype: str) -> object:
        async def query(**_: object) -> AsyncIterator[object]:
            yield sdk.AssistantMessage(
                content=[sdk.ToolUseBlock(id="t1", name="Skill", input={"skill": "ingest"})],
                model="m",
            )
            raise sdk.ResultError("stopped", data={"subtype": subtype}, exit_code=1)

        return query

    monkeypatch.setattr(sdk, "query", fake_query("error_max_turns"))
    assert asyncio.run(te.tool_calls("q", tmp_path, None)) == [("Skill", {"skill": "ingest"})]

    monkeypatch.setattr(sdk, "query", fake_query("error_during_execution"))
    with pytest.raises(sdk.ResultError):
        asyncio.run(te.tool_calls("q", tmp_path, None))
