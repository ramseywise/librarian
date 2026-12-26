"""Smoke-test the README's first path: start the local MCP server and get one search answer.

Starts `uv run librarian mcp` (or the command given after `--`), speaks MCP over stdio
(`initialize`, `tools/list`, `tools/call search_wiki`) and fails unless the search returns
results. Meant for a checkout that holds tracked files only: the `clean-clone` CI job runs it
after a plain `uv sync`, so a change that makes the server need an ignored file, an extra or a
key fails there. `tests/core/test_smoke_clean_clone.py` covers the protocol handling.

Standard library only, so it runs with `uv run --no-project python scripts/smoke_clean_clone.py`.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_COMMAND = ["uv", "run", "librarian", "mcp"]
SEARCH_TOOL = "search_wiki"
# What a first search says while the index is being built; the README tells the reader to retry.
BUILDING_MARKERS = ("still building", "index is building", "try again")


class SmokeError(Exception):
    """The server did not do what the README promises."""


class StdioClient:
    """Newline-delimited JSON-RPC over a child process's stdin and stdout."""

    def __init__(self, command: list[str], cwd: Path) -> None:
        self._proc = subprocess.Popen(
            command,
            cwd=cwd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        self._lines: queue.Queue[str | None] = queue.Queue()
        self._stderr: list[str] = []
        self._next_id = 0
        threading.Thread(target=self._pump_stdout, daemon=True).start()
        threading.Thread(target=self._pump_stderr, daemon=True).start()

    def _pump_stdout(self) -> None:
        assert self._proc.stdout is not None
        for line in self._proc.stdout:
            self._lines.put(line)
        self._lines.put(None)

    def _pump_stderr(self) -> None:
        assert self._proc.stderr is not None
        for line in self._proc.stderr:
            self._stderr.append(line)

    def stderr_tail(self, lines: int = 20) -> str:
        return "".join(self._stderr[-lines:])

    def _send(self, message: dict[str, Any]) -> None:
        assert self._proc.stdin is not None
        try:
            self._proc.stdin.write(json.dumps(message) + "\n")
            self._proc.stdin.flush()
        except (BrokenPipeError, OSError) as exc:
            raise SmokeError(f"the server closed its input: {exc}") from exc

    def notify(self, method: str) -> None:
        self._send({"jsonrpc": "2.0", "method": method})

    def request(self, method: str, params: dict[str, Any], deadline: float) -> dict[str, Any]:
        """Send one request and return its `result`; other messages on the stream are skipped."""
        self._next_id += 1
        request_id = self._next_id
        self._send({"jsonrpc": "2.0", "id": request_id, "method": method, "params": params})
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise SmokeError(f"no answer to {method} before the deadline")
            try:
                line = self._lines.get(timeout=remaining)
            except queue.Empty:
                raise SmokeError(f"no answer to {method} before the deadline") from None
            if line is None:
                raise SmokeError(f"the server exited before answering {method}")
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                # stdout carries only protocol messages; anything else breaks a real client too.
                raise SmokeError(f"non-JSON line on stdout: {line.strip()[:200]!r}") from None
            if not isinstance(message, dict) or message.get("id") != request_id:
                continue
            if "error" in message:
                raise SmokeError(f"{method} returned an error: {message['error']}")
            result = message.get("result")
            if not isinstance(result, dict):
                raise SmokeError(f"{method} returned no result object")
            return result

    def close(self) -> None:
        if self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                self._proc.wait(timeout=10)
        for stream in (self._proc.stdin, self._proc.stdout, self._proc.stderr):
            if stream is not None:
                with contextlib.suppress(OSError):
                    stream.close()


def query_argument(tool: dict[str, Any]) -> str:
    """The name of the search tool's query parameter, read from its schema."""
    schema = tool.get("inputSchema") or {}
    properties = schema.get("properties") or {}
    required = [name for name in schema.get("required") or [] if name in properties]
    for name in [*required, *properties]:
        if properties[name].get("type") == "string":
            return name
    raise SmokeError(f"{tool.get('name')} has no string parameter to put a query in")


def result_text(result: dict[str, Any]) -> str:
    """All text blocks of a `tools/call` result, joined."""
    blocks = result.get("content") or []
    return "\n".join(b.get("text", "") for b in blocks if isinstance(b, dict)).strip()


def is_building(text: str) -> bool:
    lowered = text.lower()
    return any(marker in lowered for marker in BUILDING_MARKERS)


def run(
    command: list[str],
    *,
    cwd: Path = ROOT,
    query: str = "retrieval",
    min_tools: int = 1,
    timeout_s: float = 300.0,
    retry_s: float = 3.0,
) -> dict[str, Any]:
    """Drive one session and return what was seen; raise `SmokeError` on any shortfall."""
    started = time.monotonic()
    deadline = started + timeout_s
    client = StdioClient(command, cwd)
    try:
        client.request(
            "initialize",
            {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "smoke-clean-clone", "version": "1"},
            },
            deadline,
        )
        client.notify("notifications/initialized")
        tools = client.request("tools/list", {}, deadline).get("tools") or []
        names = sorted(t.get("name", "") for t in tools)
        if len(names) < min_tools:
            raise SmokeError(f"{len(names)} tools listed, expected at least {min_tools}: {names}")
        search = next((t for t in tools if t.get("name") == SEARCH_TOOL), None)
        if search is None:
            raise SmokeError(f"no {SEARCH_TOOL} tool in {names}")
        arguments = {query_argument(search): query}
        attempts = 0
        text = ""
        while True:
            attempts += 1
            try:
                result = client.request(
                    "tools/call", {"name": SEARCH_TOOL, "arguments": arguments}, deadline
                )
            except SmokeError:
                # Only a timed-out retry is reworded; a crash or a bad line is reported as it is.
                if attempts == 1 or time.monotonic() < deadline:
                    raise
                # The server answered before, with nothing usable: that is the failure to report,
                # not which retry happened to straddle the deadline.
                raise SmokeError(
                    f"{SEARCH_TOOL} gave no results in {timeout_s:.0f} s; last answer: {text[:300]!r}"
                ) from None
            text = result_text(result)
            if result.get("isError"):
                raise SmokeError(f"{SEARCH_TOOL} failed: {text[:300]}")
            if text and not is_building(text):
                break
            if time.monotonic() + retry_s >= deadline:
                raise SmokeError(
                    f"{SEARCH_TOOL} gave no results in {timeout_s:.0f} s; last answer: {text[:300]!r}"
                )
            time.sleep(retry_s)
        return {
            "tools": names,
            "attempts": attempts,
            "seconds": round(time.monotonic() - started, 1),
            "answer_chars": len(text),
            "first_line": text.splitlines()[0][:160],
        }
    except SmokeError as exc:
        tail = client.stderr_tail()
        if not tail:
            raise
        raise SmokeError(f"{exc}\n--- server stderr (last lines) ---\n{tail}") from exc
    finally:
        client.close()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--query", default="retrieval", help="what to search for")
    ap.add_argument("--min-tools", type=int, default=1, help="fail when fewer tools are listed")
    ap.add_argument("--timeout", type=float, default=300.0, help="seconds for the whole session")
    ap.add_argument(
        "command", nargs="*", help="server command after `--` (default: uv run librarian mcp)"
    )
    args = ap.parse_args(argv)
    try:
        seen = run(
            args.command or DEFAULT_COMMAND,
            query=args.query,
            min_tools=args.min_tools,
            timeout_s=args.timeout,
        )
    except SmokeError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(seen, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
