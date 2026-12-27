"""Does a skill start when the request is in the user's own words?

Each skill may keep `.claude/skills/<name>/evals/trigger-eval.json`: a list of
`{"query", "should_trigger", "note"}`. For each query this starts one headless agent turn with
the project's skills loaded and every tool denied, so nothing runs, and reads the tool calls the
model asked for. A query fired when the model called `Skill` for that skill; the first-tool check
passes when that call came before any other tool. Slash commands are left out of the sets: the
harness expands those itself, so they test nothing about the description.

Every query is a paid model call (one turn with the project context). Run it by hand after
changing a skill's description, never in CI:

    librarian jobs trigger-eval ingest curriculum [--model M] [--dry-run]

One row per skill is appended to `<logs>/skills/trigger-evals.jsonl`. Exit 1 when a query that
should fire did not, or one that should not did.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any

from librarian.config import get_settings
from librarian.jobs.runner import without_session_marker

SKILLS_DIR = Path(".claude/skills")
EVAL_FILE = Path("evals/trigger-eval.json")
MAX_BUDGET_USD = 0.5  # per query; one turn costs far less


def load_queries(skill: str, root: Path) -> list[dict[str, Any]]:
    """The skill's trigger set. Raises ValueError when it is missing or malformed."""
    path = root / SKILLS_DIR / skill / EVAL_FILE
    if not path.is_file():
        raise ValueError(f"{path}: no trigger set")
    rows = json.loads(path.read_text(encoding="utf-8"))
    for n, row in enumerate(rows, 1):
        if not isinstance(row.get("query"), str) or not isinstance(row.get("should_trigger"), bool):
            raise ValueError(
                f"{path}: entry {n} needs a string `query` and a boolean `should_trigger`"
            )
        if row["query"].lstrip().startswith("/"):
            raise ValueError(
                f"{path}: entry {n} is a slash command, which the harness expands itself"
            )
    return rows


def classify(calls: list[tuple[str, dict[str, Any]]], skill: str) -> dict[str, Any]:
    """`fired` and `first_tool_ok` for one query, from the tool calls in the order they were made."""

    def is_skill(call: tuple[str, dict[str, Any]]) -> bool:
        name, tool_input = call
        return name == "Skill" and str(tool_input.get("skill", "")).split(":")[-1] == skill

    return {
        "fired": any(is_skill(c) for c in calls),
        "first_tool_ok": bool(calls) and is_skill(calls[0]),
        "first_tool": calls[0][0] if calls else None,
    }


def build_options(cwd: Path, model: str | None) -> dict[str, Any]:
    """`ClaudeAgentOptions` fields: project skills loaded, nothing allowed, one turn."""
    options: dict[str, Any] = {
        "cwd": str(cwd),
        "permission_mode": "dontAsk",
        "allowed_tools": [],
        "setting_sources": ["project"],
        "max_turns": 1,
        "max_budget_usd": MAX_BUDGET_USD,
    }
    if model:
        options["model"] = model
    return options


async def tool_calls(
    query_text: str, cwd: Path, model: str | None
) -> list[tuple[str, dict[str, Any]]]:
    """The tool calls the model asked for in its first turn, in order. None of them runs."""
    from claude_agent_sdk import (
        AssistantMessage,
        ClaudeAgentOptions,
        ResultError,
        ToolUseBlock,
        query,
    )

    calls: list[tuple[str, dict[str, Any]]] = []
    with without_session_marker():
        try:
            async for message in query(
                prompt=query_text, options=ClaudeAgentOptions(**build_options(cwd, model))
            ):
                if isinstance(message, AssistantMessage):
                    calls += [
                        (b.name, dict(b.input))
                        for b in message.content
                        if isinstance(b, ToolUseBlock)
                    ]
        except ResultError as exc:
            # A turn that asks for a tool ends the one-turn run with this error: the expected
            # stop, with the calls already collected. Any other failure is a real one.
            if exc.subtype != "error_max_turns":
                raise
    return calls


def score(skill: str, rows: list[dict[str, Any]], results: list[dict[str, Any]]) -> dict[str, Any]:
    """Counts for one skill: fired out of those that should, first-tool passes, wrong fires."""
    pairs = list(zip(rows, results, strict=True))
    should = [r for row, r in pairs if row["should_trigger"]]
    return {
        "skill": skill,
        "should_fire": len(should),
        "fired": sum(r["fired"] for r in should),
        "first_tool_ok": sum(r["first_tool_ok"] for r in should),
        "wrong_fires": sum(r["fired"] for row, r in pairs if not row["should_trigger"]),
        "missed": [row["query"] for row, r in pairs if row["should_trigger"] and not r["fired"]],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="librarian jobs trigger-eval", description=(__doc__ or "").split("\n\n")[0]
    )
    parser.add_argument("skills", nargs="+")
    parser.add_argument("--model", help="model id; default is the CLI's own")
    parser.add_argument("--dry-run", action="store_true", help="list the queries, call nothing")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    try:
        sets = {skill: load_queries(skill, args.root) for skill in args.skills}
    except (ValueError, json.JSONDecodeError) as exc:
        print(f"trigger-eval: {exc}", file=sys.stderr)
        return 2
    if args.dry_run:
        for skill, rows in sets.items():
            for row in rows:
                print(f"{skill}: [{'fire' if row['should_trigger'] else 'stay'}] {row['query']}")
        return 0
    try:
        import claude_agent_sdk  # noqa: F401
    except ImportError:
        print("trigger-eval: claude-agent-sdk missing; run `uv sync --extra jobs`", file=sys.stderr)
        return 2
    failed = False
    out = get_settings().logs_dir / "skills" / "trigger-evals.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    for skill, rows in sets.items():
        results = []
        for row in rows:
            result = classify(asyncio.run(tool_calls(row["query"], args.root, args.model)), skill)
            results.append(result)
            print(
                f"{skill}: fired={result['fired']} first_tool={result['first_tool']} | {row['query']}"
            )
        summary = score(skill, rows, results)
        print(
            f"{skill}: fired {summary['fired']} of {summary['should_fire']}, first tool was the "
            f"skill in {summary['first_tool_ok']}, wrong fires {summary['wrong_fires']}"
        )
        failed = failed or summary["fired"] < summary["should_fire"] or summary["wrong_fires"] > 0
        skill_file = args.root / SKILLS_DIR / skill / "SKILL.md"
        summary |= {
            "ts": date.today().isoformat(),
            "model": args.model,
            "skill_sha256": hashlib.sha256(skill_file.read_bytes()).hexdigest(),
        }
        with out.open("a", encoding="utf-8") as f:
            f.write(json.dumps(summary) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
