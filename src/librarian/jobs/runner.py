"""`librarian jobs run <name>`: unattended jobs through the Claude Agent SDK.

A job is zero or more plain commands (scrapers, the indexer) followed by an optional skill run
headless with the same `.claude/skills/` the human uses. The agent runs in `dontAsk`
mode: any tool not on the job's allow list is denied, never prompted for. Git is stage-only,
the user's global rule: `commit`, `push`, `reset`, `stash`, `rebase` and `merge` are disallowed
for every job. Install the SDK with `uv sync --extra jobs`.

    librarian jobs list
    librarian jobs run wiki-weekly --dry-run     # print the plan, call nothing
    librarian jobs run feeds-ingest
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from librarian.config import get_settings

# Read-only tools and the wiki's own MCP search every skill job may use.
READ_TOOLS = [
    "Read",
    "Glob",
    "Grep",
    "Skill",
    "mcp__librarian__search_wiki",
    "mcp__librarian__read_page",
]


def _cli(*verbs: str) -> list[str]:
    """Allow rules for exact `librarian` verbs (prefix match, so arguments are free)."""
    return [f"Bash(uv run librarian {verb}:*)" for verb in verbs]


# Per job, only the verbs it needs. Never `scrape`, `ingest notion|linear|pdf`, `wiki rename` or
# anything else that fetches or rewrites existing pages.
WIKI_WEEKLY_CLI = _cli(
    "wiki stats",
    "wiki week",
    "wiki snapshot",
    "wiki check",
    "wiki graph",
    "wiki gaps",
    "wiki log weekly",
)
WEEKLY_CLI = _cli("wiki stats", "wiki check", "courses check")
# Ingest of the fetched queue files: triage, compile, verify, mark. The scrapers are the job's
# own `commands`, not the agent's.
FEEDS_INGEST_CLI = _cli(
    "ingest triage",
    "ingest status",
    "ingest pending",
    "ingest mark",
    "ingest lint-raw",
    "wiki stats",
    "wiki check",
    "wiki index-add",
    "wiki verify",
    "wiki relink",
    "wiki log ingest",
)
# The repo audit reads the mirrors and the code index, and writes its report beside the mirrors
# (gitignored). It marks only the repos it names; it never pulls, so no network.
REPO_AUDIT_TOOLS = [
    "mcp__librarian__list_repos",
    "mcp__librarian__repo_map",
    "mcp__librarian__get_file_symbols",
    "mcp__librarian__find_symbol",
    "Bash(uv run codemap-watch --changes:*)",
    "Bash(uv run codemap-watch --mark-audited:*)",
    "Bash(uv run codemap-watch --backlog)",
    # A commit's patch comes through codemap-watch, never a git rule: `Bash(git diff:*)` would admit
    # any diff in any repo, while `--diff` takes only a hash on a mirror's history and caps it.
    "Bash(uv run codemap-watch --diff:*)",
    # Claude Code checks Write against Edit rules: a `Write(path)` allow rule matches nothing, which
    # is why the job never saved a report until this rule became `Edit(...)` (checked 2026-12-26,
    # claude-agent-sdk 0.2.200). The skill, not a rule, keeps the backlog edited in place (Ramsey
    # ticks items off in it), because Edit(path) also admits a whole rewrite.
    "Edit(.codemap_watch/audits/**)",
]
# The prototyping repo the audit compares against: its markdown, hooks and templates are not in
# the code index, so the job reads the checkout itself. Read-only: no job has a write rule there.
PROTOTYPING_REPO_ENV = "GALACTUS_DIR"
PROTOTYPING_REPO_SIBLING = "galactus"
WEEKLY_MAKE = ["Bash(make review-findings)", "Bash(make signals)", "Bash(make deck-check)"]
# The agent compiles into the wiki and nowhere else; the manifest is written by `ingest mark`.
FEEDS_INGEST_WRITE = ["Edit(data/wiki/**)"]  # Edit rules cover Write too (see REPO_AUDIT_TOOLS)
GIT_STAGE_ONLY = ["Bash(git status:*)", "Bash(git diff:*)", "Bash(git add:*)"]

# No job may change these: `data/raw/` is append-only (the scrapers, run as the job's `commands`,
# are its only writer), and the skills, git state and secrets are not the agent's to edit.
NO_WRITE_PATHS = ["data/raw/**", "**/private/**", ".claude/**", ".git/**", ".env", ".env.*"]
# No job may read these: private pages never leave the machine.
NO_READ_PATHS = ["**/private/**", ".env", ".env.*"]
# Commands that change files behind a path rule's back (the rules guard the file tools, not the
# shell). None is on an allow list; the deny keeps it so if an allow rule is ever widened.
SHELL_BYPASSES = [
    "mv",
    "cp",
    "rm",
    "ln",
    "rsync",
    "tee",
    "dd",
    "sed",
    "truncate",
    "install",
    "git restore",
    "git checkout",
    "git switch",
    "git clean",
    "git rm",
    "git mv",
    "git apply",
    "git revert",
    "git cherry-pick",
    "git config",
]
# Denied for every job, whatever the skill asks for. Deny rules win over allow rules.
ALWAYS_DENIED = [
    "Bash(git commit:*)",
    "Bash(git push:*)",
    "Bash(git reset:*)",
    "Bash(git stash:*)",
    "Bash(git rebase:*)",
    "Bash(git merge:*)",
    "Bash(gh pr:*)",
    *(f"Bash({command}:*)" for command in SHELL_BYPASSES),
    # Grep and Glob read files too; denied by name so no reliance on Read rules covering them.
    *(f"{tool}({path})" for path in NO_READ_PATHS for tool in ("Read", "Grep", "Glob")),
    *(f"Edit({path})" for path in NO_WRITE_PATHS),  # an Edit rule covers Write as well
    "WebFetch",
    "WebSearch",
]


@dataclass(frozen=True)
class Job:
    description: str
    commands: tuple[tuple[str, ...], ...] = ()  # run first, in order, plain subprocesses
    prompt: str | None = None  # the skill invocation; None = commands only
    allowed_tools: list[str] = field(default_factory=list)
    max_turns: int = 60
    max_budget_usd: float = 5.0
    reads_prototyping_repo: bool = False


JOBS: dict[str, Job] = {
    "feeds-ingest": Job(
        description="scrape feeds and arXiv, then /learn on the new items (stages, never commits)",
        commands=(
            ("uv", "run", "librarian", "scrape", "feeds"),
            ("uv", "run", "librarian", "scrape", "arxiv"),
        ),
        prompt="/learn",
        allowed_tools=[*READ_TOOLS, *FEEDS_INGEST_WRITE, *FEEDS_INGEST_CLI, *GIT_STAGE_ONLY],
        max_turns=150,
        max_budget_usd=10.0,
    ),
    "wiki-weekly": Job(
        description="the wiki's weekly review (/wiki-weekly); read-only, prints the report",
        prompt="/wiki-weekly",
        allowed_tools=[*READ_TOOLS, *WIKI_WEEKLY_CLI],
    ),
    "weekly": Job(
        description="the course's weekly health report (/weekly); read-only, prints the report",
        prompt="/weekly",
        allowed_tools=[*READ_TOOLS, *WEEKLY_CLI, *WEEKLY_MAKE, "Bash(uv run pytest:*)"],
    ),
    "codemap": Job(
        description="reindex the configured repos (no model involved)",
        commands=(("uv", "run", "codemap"),),
    ),
    "youtube-scrape": Job(
        description=(
            "fetch up to 15 new YouTube transcripts into data/raw/youtube/ (no model involved); "
            "small batches so YouTube does not block the IP"
        ),
        commands=(
            (
                "uv",
                "run",
                "librarian",
                "scrape",
                "youtube",
                "--since-days",
                "14",
                "--max-per-channel",
                "3",
                "--min-words",
                "600",
                "--max-minutes",
                "45",
                "--max-requests",
                "15",
            ),
        ),
    ),
    "codemap-watch": Job(
        description="pull the watched GitHub repos, then reindex (no model involved)",
        commands=(("uv", "run", "codemap-watch"), ("uv", "run", "codemap")),
    ),
    "repo-audit": Job(
        description="audit the three watched repos longest unread (/repo-audit); writes a report",
        prompt="/repo-audit",
        allowed_tools=[*READ_TOOLS, *REPO_AUDIT_TOOLS],
        max_turns=80,
        max_budget_usd=3.0,
        reads_prototyping_repo=True,
    ),
    "claim-support": Job(
        description=(
            "score 30 sampled public pages against their raw sources (calls the judge model "
            "through the API; cached, so a re-run pays only for changed paragraphs)"
        ),
        commands=(("uv", "run", "librarian", "wiki", "claim-support"),),
    ),
    "codemap-discover": Job(
        description="propose new fast-growing GitHub repos to watch (no model involved)",
        commands=(("uv", "run", "codemap-watch", "--discover"),),
    ),
}


def prototyping_repo(cwd: Path) -> Path | None:
    """The prototyping repo's checkout: `$GALACTUS_DIR`, else a `galactus` directory beside `cwd`."""
    named = os.environ.get(PROTOTYPING_REPO_ENV)
    path = Path(named).expanduser() if named else cwd.parent / PROTOTYPING_REPO_SIBLING
    return path if path.is_dir() else None


def build_options(job: Job, cwd: Path) -> dict[str, Any]:
    """The `ClaudeAgentOptions` fields for a job, as a dict so tests can read them without the SDK."""
    extra = prototyping_repo(cwd) if job.reads_prototyping_repo else None
    return {
        "add_dirs": [str(extra)] if extra else [],
        "cwd": str(cwd),
        "permission_mode": "dontAsk",
        "allowed_tools": list(job.allowed_tools),
        "disallowed_tools": list(ALWAYS_DENIED),
        "setting_sources": ["project"],  # loads .claude/skills/ and CLAUDE.md
        "max_turns": job.max_turns,
        "max_budget_usd": job.max_budget_usd,
    }


# Set by a running Claude Code session. A nested agent that inherits it can think it is a child of
# that session. `ClaudeAgentOptions.env` is merged over `os.environ` by the SDK (never a
# replacement), so a key cannot be removed through it; the marker has to leave `os.environ`.
SESSION_MARKER_ENV = "CLAUDECODE"


@contextmanager
def without_session_marker() -> Iterator[None]:
    """Run the body with `CLAUDECODE` absent from `os.environ`, then put it back."""
    saved = os.environ.pop(SESSION_MARKER_ENV, None)
    try:
        yield
    finally:
        if saved is not None:
            os.environ[SESSION_MARKER_ENV] = saved


def _log(name: str, row: dict[str, Any]) -> None:
    path = get_settings().logs_dir / "jobs.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    row = {"time": datetime.now().isoformat(timespec="seconds"), "job": name, **row}
    with path.open("a") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")


DENIED_INPUT_CHARS = 200
_PRIVATE_PATH = re.compile(r"\S*private/\S*")


def denied_calls(denials: list[Any] | None) -> list[dict[str, str]]:
    """The tool calls a run was refused, as `{tool, input}` rows for jobs.jsonl: the input as
    compact JSON, any path through a `private/` directory replaced, cut to DENIED_INPUT_CHARS.
    The log gets pasted into issues and reviews, so it never names a private page."""
    rows: list[dict[str, str]] = []
    for denial in denials or []:
        entry = denial if isinstance(denial, dict) else {}
        tool = str(entry.get("tool_name") or "?")
        raw = entry.get("tool_input", "")
        text = raw if isinstance(raw, str) else json.dumps(raw, ensure_ascii=False, sort_keys=True)
        text = _PRIVATE_PATH.sub("<private path>", text)
        if len(text) > DENIED_INPUT_CHARS:
            text = text[: DENIED_INPUT_CHARS - 3] + "..."
        rows.append({"tool": tool, "input": text})
    return rows


async def _run_agent(job: Job, cwd: Path) -> dict[str, Any]:
    try:
        from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query
    except ImportError:
        print("jobs: claude-agent-sdk missing; run `uv sync --extra jobs`", file=sys.stderr)
        return {"ok": False, "error": "sdk missing"}
    assert job.prompt is not None
    options = ClaudeAgentOptions(**build_options(job, cwd))
    outcome: dict[str, Any] = {"ok": False, "error": "no result message"}
    with without_session_marker():
        async for message in query(prompt=job.prompt, options=options):
            if isinstance(message, ResultMessage):
                if message.result:
                    print(message.result)
                outcome = {
                    "ok": not message.is_error,
                    "turns": message.num_turns,
                    "cost_usd": message.total_cost_usd,
                    "denials": len(message.permission_denials or []),
                    "denied": denied_calls(message.permission_denials),
                }
    return outcome


# Exit code of a start refused because the same job is still running (EX_TEMPFAIL: try later).
ALREADY_RUNNING = 75


def _lock_path(name: str) -> Path:
    return get_settings().logs_dir / "locks" / f"{name}.pid"


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:  # it exists, under another user
        return True
    return True


def _held_by(path: Path) -> int | None:
    """The pid written in a lockfile, or None when the file is gone, empty or not a number."""
    try:
        return int(path.read_text().strip())
    except (OSError, ValueError):
        return None


def acquire_lock(name: str) -> int | None:
    """Take the job's pid lockfile. Returns None when this process now holds it, or the pid of
    the live process that does. A lockfile whose pid is dead (or unreadable) is taken over, with
    a `lock_takeover` row in jobs.jsonl. A pid the system has since given to another process
    reads as live: the cost is one refused run, and deleting the file clears it."""
    path = _lock_path(name)
    path.parent.mkdir(parents=True, exist_ok=True)
    for _ in range(2):
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            holder = _held_by(path)
            if holder is not None and _alive(holder):
                return holder
            _log(name, {"event": "lock_takeover", "stale_pid": holder})
            path.unlink(missing_ok=True)
            continue
        with os.fdopen(fd, "w") as handle:
            handle.write(str(os.getpid()))
        return None
    # Lost the takeover to another starter between the unlink and the create.
    return _held_by(path) or -1


def release_lock(name: str) -> None:
    path = _lock_path(name)
    if _held_by(path) == os.getpid():
        path.unlink(missing_ok=True)


def run_job(name: str, dry_run: bool = False, cwd: Path | None = None) -> int:
    job = JOBS[name]
    cwd = cwd or get_settings().root
    if dry_run:
        for command in job.commands:
            print("command:", " ".join(command))
        if job.prompt:
            print("prompt: ", job.prompt)
            print(json.dumps(build_options(job, cwd), indent=2))
        return 0
    holder = acquire_lock(name)
    if holder is not None:
        print(f"jobs: {name} already running (pid {holder})", file=sys.stderr)
        _log(name, {"event": "refused", "running_pid": holder})
        return ALREADY_RUNNING
    try:
        return _run_locked(name, job, cwd)
    finally:
        release_lock(name)


def _run_locked(name: str, job: Job, cwd: Path) -> int:
    _log(name, {"event": "start", "pid": os.getpid()})
    for command in job.commands:
        done = subprocess.run(command, cwd=cwd, check=False)
        if done.returncode != 0:
            _log(name, {"ok": False, "failed_command": " ".join(command), "code": done.returncode})
            return done.returncode
    outcome: dict[str, Any] = {"ok": True}
    if job.prompt:
        outcome = asyncio.run(_run_agent(job, cwd))
    _log(name, outcome)
    return 0 if outcome.get("ok") else 1


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args[:1] == ["list"]:
        for name, job in JOBS.items():
            print(f"{name:<14} {job.description}")
        return 0
    parser = argparse.ArgumentParser(
        prog="librarian jobs run", description=(__doc__ or "").split("\n\n")[0]
    )
    parser.add_argument("name", choices=sorted(JOBS))
    parser.add_argument("--dry-run", action="store_true", help="print the plan, run nothing")
    ns = parser.parse_args(args)
    return run_job(ns.name, ns.dry_run)


if __name__ == "__main__":
    sys.exit(main())
