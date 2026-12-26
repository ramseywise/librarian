"""scripts/smoke_clean_clone.py: one MCP session over stdio against a fake server."""

from __future__ import annotations

import importlib.util
import sys
import textwrap
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location(
    "smoke_clean_clone", ROOT / "scripts" / "smoke_clean_clone.py"
)
assert _spec and _spec.loader
smoke = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(smoke)

# A stand-in server: answers initialize and tools/list, and answers the search from a script of
# replies given on the command line (one per call; the last one repeats).
FAKE_SERVER = textwrap.dedent(
    """
    import json, sys, time

    replies = json.loads(sys.argv[1])
    tools = json.loads(sys.argv[2])
    calls = 0
    for line in sys.stdin:
        msg = json.loads(line)
        if "id" not in msg:
            continue
        method = msg["method"]
        if method == "initialize":
            result = {"protocolVersion": "2025-06-18", "capabilities": {}, "serverInfo": {}}
        elif method == "tools/list":
            # A notification first: the client must skip messages that are not its answer.
            print(json.dumps({"jsonrpc": "2.0", "method": "notifications/message"}), flush=True)
            result = {"tools": tools}
        else:
            reply = replies[min(calls, len(replies) - 1)]
            calls += 1
            if reply == "EXIT":
                sys.exit(3)
            if reply == "SLOW":
                time.sleep(30)
            if reply == "GARBAGE":
                print("loading model...", flush=True)
                continue
            result = {
                "content": [{"type": "text", "text": reply.removeprefix("ERROR:")}],
                "isError": reply.startswith("ERROR:"),
                "echo": msg["params"]["arguments"],
            }
        print(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": result}), flush=True)
    """
)

SEARCH = {
    "name": "search_wiki",
    "inputSchema": {
        "type": "object",
        "properties": {"limit": {"type": "integer"}, "query": {"type": "string"}},
        "required": ["query"],
    },
}


def _command(tmp_path: Path, replies: list[str], tools: list[dict] | None = None) -> list[str]:
    import json

    server = tmp_path / "fake_server.py"
    server.write_text(FAKE_SERVER)
    return [sys.executable, str(server), json.dumps(replies), json.dumps(tools or [SEARCH])]


def _run(
    tmp_path: Path,
    replies: list[str],
    *,
    tools: list[dict] | None = None,
    timeout_s: float = 20.0,
    min_tools: int = 1,
) -> dict:
    return smoke.run(
        _command(tmp_path, replies, tools),
        cwd=tmp_path,
        timeout_s=timeout_s,
        retry_s=0.05,
        min_tools=min_tools,
    )


def test_a_search_answer_passes(tmp_path: Path) -> None:
    seen = _run(tmp_path, ["1. RAG Evaluation (rag/rag-evaluation)"])
    assert seen["tools"] == ["search_wiki"]
    assert seen["attempts"] == 1
    assert seen["first_line"].startswith("1. RAG Evaluation")


def test_retries_while_the_index_is_building(tmp_path: Path) -> None:
    seen = _run(tmp_path, ["The index is still building; try again shortly.", "1. A page"])
    assert seen["attempts"] == 2


def test_an_index_that_never_finishes_fails(tmp_path: Path) -> None:
    with pytest.raises(smoke.SmokeError, match="no results"):
        _run(tmp_path, ["The index is still building."], timeout_s=3.0)


def test_an_empty_answer_fails(tmp_path: Path) -> None:
    with pytest.raises(smoke.SmokeError, match="no results"):
        _run(tmp_path, [""], timeout_s=3.0)


def test_a_retry_that_runs_past_the_deadline_still_reports_no_results(tmp_path: Path) -> None:
    # Under load the last retry can straddle the deadline: the failure is the empty answer the
    # server already gave, not which call happened to be in flight when time ran out.
    with pytest.raises(smoke.SmokeError, match=r"no results.*still building"):
        _run(tmp_path, ["The index is still building.", "SLOW"], timeout_s=3.0)


def test_a_tool_error_fails(tmp_path: Path) -> None:
    with pytest.raises(smoke.SmokeError, match="search_wiki failed: no index"):
        _run(tmp_path, ["ERROR:no index"])


def test_a_missing_search_tool_fails(tmp_path: Path) -> None:
    with pytest.raises(smoke.SmokeError, match="no search_wiki tool"):
        _run(tmp_path, ["x"], tools=[{"name": "read_page", "inputSchema": {}}])


def test_too_few_tools_fails(tmp_path: Path) -> None:
    with pytest.raises(smoke.SmokeError, match="expected at least 5"):
        _run(tmp_path, ["x"], min_tools=5)


def test_a_server_that_exits_fails(tmp_path: Path) -> None:
    with pytest.raises(smoke.SmokeError, match="exited before answering tools/call"):
        _run(tmp_path, ["EXIT"])


def test_a_stray_print_on_stdout_fails(tmp_path: Path) -> None:
    """A real client reads stdout as protocol only, so a log line there is a defect."""
    with pytest.raises(smoke.SmokeError, match="non-JSON line on stdout"):
        _run(tmp_path, ["GARBAGE"])


def test_query_argument_prefers_a_required_string() -> None:
    assert smoke.query_argument(SEARCH) == "query"
    with pytest.raises(smoke.SmokeError, match="no string parameter"):
        smoke.query_argument(
            {"name": "t", "inputSchema": {"properties": {"n": {"type": "integer"}}}}
        )


def test_main_reports_failure_with_exit_1(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    command = _command(tmp_path, ["ERROR:no index"])
    assert smoke.main(["--timeout", "20", "--", *command]) == 1
    assert "FAIL: search_wiki failed" in capsys.readouterr().err
