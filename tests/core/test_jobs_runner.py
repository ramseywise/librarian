"""Job definitions: restrictive by construction, and `--dry-run` calls nothing."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from librarian.jobs.runner import (
    ALWAYS_DENIED,
    JOBS,
    Job,
    build_options,
    denied_calls,
    main,
    run_job,
    without_session_marker,
)


def _glob(pattern: str) -> re.Pattern[str]:
    """A gitignore-style path glob: `**/` any depth (or none), `**` anything, `*` within a segment."""
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif pattern.startswith("**", i):
            out, i = out + ".*", i + 2
        elif pattern[i] == "*":
            out, i = out + "[^/]*", i + 1
        else:
            out, i = out + re.escape(pattern[i]), i + 1
    return re.compile(out + "$")


def _matches(rule: str, tool: str, target: str) -> bool:
    """Whether a `Tool(spec)` rule covers `target` (a command or a repo-relative path)."""
    m = re.fullmatch(r"(\w+)(?:\((.*)\))?", rule)
    if not m:
        return False
    rule_tool, spec = m.group(1), m.group(2)
    if spec is None:
        return rule_tool == tool
    # As Claude Code checks them: an `Edit(path)` rule covers Write as well, and a `Write(path)` rule
    # matches nothing (probed 2026-12-26, claude-agent-sdk 0.2.200).
    if rule_tool == "Write":
        return False
    if rule_tool != tool and not (rule_tool == "Edit" and tool == "Write"):
        return False
    if tool == "Bash":
        if spec.endswith(":*"):
            prefix = spec[:-2]
            return target == prefix or target.startswith(prefix + " ")
        return target == spec
    return bool(_glob(spec).match(target))


def _permitted(name: str, tool: str, target: str) -> bool:
    """The order of dontAsk mode: a deny always wins, then only an allow admits."""
    opts = build_options(JOBS[name], Path("/repo"))
    if any(_matches(r, tool, target) for r in opts["disallowed_tools"]):
        return False
    return any(_matches(r, tool, target) for r in opts["allowed_tools"])


WRITING_VERBS = [
    "scrape feeds",
    "scrape repos",
    "ingest notion",
    "ingest linear",
    "ingest pdf",
    "wiki rename Old New",
    "mcp --rebuild",
    "api",
]


@pytest.mark.parametrize("verb", WRITING_VERBS)
@pytest.mark.parametrize("name", sorted(JOBS))
def test_no_job_admits_fetching_or_rewriting_verbs(name: str, verb: str) -> None:
    assert not _permitted(name, "Bash", f"uv run librarian {verb}")


def test_each_job_admits_only_its_verbs() -> None:
    assert _permitted("wiki-weekly", "Bash", "uv run librarian wiki stats --json")
    assert _permitted("wiki-weekly", "Bash", "uv run librarian wiki log weekly x")
    assert not _permitted("wiki-weekly", "Bash", "uv run librarian wiki relink")
    assert _permitted("feeds-ingest", "Bash", "uv run librarian wiki relink")
    assert not _permitted("feeds-ingest", "Bash", "uv run librarian wiki rename A B")
    assert not _permitted("weekly", "Bash", "uv run librarian ingest mark x")
    assert not _permitted("weekly", "Bash", "make scrape")


PROTECTED_FILES = [
    "data/raw/web/2026-11-01-feed-x.md",
    "data/wiki/private/secret.md",
    "data/courses/private/leetcode/a.md",
    ".claude/skills/learn/SKILL.md",
    ".git/config",
    ".env",
]


@pytest.mark.parametrize("path", PROTECTED_FILES)
@pytest.mark.parametrize("tool", ["Write", "Edit"])
@pytest.mark.parametrize("name", sorted(JOBS))
def test_no_job_writes_protected_paths(name: str, tool: str, path: str) -> None:
    assert not _permitted(name, tool, path)


def test_feeds_ingest_writes_the_wiki_only() -> None:
    assert _permitted("feeds-ingest", "Write", "data/wiki/rag/new-page.md")
    assert _permitted("feeds-ingest", "Edit", "data/wiki/_index.md")
    assert not _permitted("feeds-ingest", "Write", "data/wiki/private/x.md")
    assert not _permitted("feeds-ingest", "Write", "data/courses/programming/a.md")
    assert not _permitted("feeds-ingest", "Write", "src/librarian/config.py")


@pytest.mark.parametrize("path", ["data/wiki/private/a.md", "data/courses/private/b/c.md", ".env"])
@pytest.mark.parametrize("tool", ["Read", "Grep", "Glob"])
@pytest.mark.parametrize("name", sorted(JOBS))
def test_no_job_reads_private_or_secrets(name: str, tool: str, path: str) -> None:
    assert not _permitted(name, tool, path)
    opts = build_options(JOBS[name], Path("/repo"))
    assert any(_matches(r, tool, path) for r in opts["disallowed_tools"])


def test_jobs_still_read_raw_sources() -> None:
    assert _permitted("feeds-ingest", "Read", "data/raw/web/x.md")


# Each of these would sidestep the path rules on the file tools. They are denied outright, so a
# later widening of an allow rule cannot admit them.
SHELL_BYPASS_COMMANDS = [
    "mv data/wiki/a.md data/raw/web/a.md",
    "cp data/wiki/a.md data/raw/web/a.md",
    "rm data/raw/web/a.md",
    "git restore data/raw/web/a.md",
    "git checkout -- data/raw/web/a.md",
    "git checkout HEAD~1 -- data/raw",
    "git switch -",
    "git clean -fd",
    "git rm data/raw/web/a.md",
    "git mv data/raw/a.md data/raw/b.md",
    "git apply patch.diff",
    "git revert HEAD",
    "git cherry-pick abc123",
    "sed -i s/a/b/ data/raw/web/a.md",
    "tee data/raw/web/a.md",
    "ln -sf /etc/passwd data/wiki/a.md",
    "rsync -a x/ data/raw/",
    "dd of=data/raw/web/a.md",
    "truncate -s 0 data/raw/web/a.md",
    "git config core.hooksPath /tmp/h",
]


@pytest.mark.parametrize("command", SHELL_BYPASS_COMMANDS)
@pytest.mark.parametrize("name", sorted(JOBS))
def test_shell_bypasses_are_refused(name: str, command: str) -> None:
    assert not _permitted(name, "Bash", command)
    opts = build_options(JOBS[name], Path("/repo"))
    assert any(_matches(r, "Bash", command) for r in opts["disallowed_tools"])


@pytest.mark.parametrize("command", SHELL_BYPASS_COMMANDS)
def test_a_widened_allow_still_loses_to_the_deny(command: str) -> None:
    widened = Job(description="x", prompt="/learn", allowed_tools=["Bash(mv:*)", "Bash(git:*)"])
    opts = build_options(widened, Path("/repo"))
    assert any(_matches(r, "Bash", command) for r in opts["disallowed_tools"])


@pytest.mark.parametrize("name", sorted(JOBS))
def test_every_job_denies_commit_and_push(name: str) -> None:
    opts = build_options(JOBS[name], Path("/repo"))
    assert opts["permission_mode"] == "dontAsk"
    assert "Bash(git commit:*)" in opts["disallowed_tools"]
    assert "Bash(git push:*)" in opts["disallowed_tools"]
    assert opts["disallowed_tools"] == ALWAYS_DENIED


@pytest.mark.parametrize("name", sorted(JOBS))
def test_no_job_allows_open_bash_or_git_write(name: str) -> None:
    allowed = JOBS[name].allowed_tools
    assert "Bash" not in allowed
    assert not any(t.startswith(("Bash(git commit", "Bash(git push")) for t in allowed)


def test_repo_audit_writes_its_report_and_nothing_else() -> None:
    assert _permitted("repo-audit", "Write", ".codemap_watch/audits/2026-12-25.md")
    assert _permitted("repo-audit", "Write", ".codemap_watch/audits/profiles/o--r.md")
    assert not _permitted("repo-audit", "Write", ".codemap_watch/state.json")
    assert not _permitted("repo-audit", "Write", ".codemap_watch/owner--repo/setup.py")
    assert not _permitted("repo-audit", "Write", "data/wiki/rag/x.md")
    assert not _permitted("repo-audit", "Write", "data/courses/ai-engineering/x.md")
    assert _permitted("repo-audit", "Bash", "uv run codemap-watch --changes --next 3")
    assert _permitted("repo-audit", "Bash", "uv run codemap-watch --mark-audited o/r")
    assert _permitted("repo-audit", "Bash", "uv run codemap-watch --backlog")
    assert _permitted("repo-audit", "Bash", "uv run codemap-watch --diff abc1234 --only o/r")
    assert not _permitted("repo-audit", "Bash", "git -C .codemap_watch/o--r diff HEAD~1")
    assert not _permitted("repo-audit", "Bash", "uv run codemap-watch")
    assert not _permitted("repo-audit", "Bash", "uv run codemap-watch --sync-stars")
    assert not _permitted("repo-audit", "Bash", "uv run codemap-watch --discover")
    assert _permitted("repo-audit", "Edit", ".codemap_watch/audits/backlog.md")


def test_repo_audit_can_read_the_prototyping_repo_and_no_other_job_can(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo, sibling = tmp_path / "librarian", tmp_path / "galactus"
    repo.mkdir()
    monkeypatch.delenv("GALACTUS_DIR", raising=False)
    assert build_options(JOBS["repo-audit"], repo)["add_dirs"] == []  # no checkout: skipped
    sibling.mkdir()
    assert build_options(JOBS["repo-audit"], repo)["add_dirs"] == [str(sibling)]
    named = tmp_path / "elsewhere"
    named.mkdir()
    monkeypatch.setenv("GALACTUS_DIR", str(named))
    assert build_options(JOBS["repo-audit"], repo)["add_dirs"] == [str(named)]
    for name, job in JOBS.items():
        if name != "repo-audit":
            assert build_options(job, repo)["add_dirs"] == []
    # Nothing in the checkout is writable: the only write rules are relative to this repo.
    assert not _permitted("repo-audit", "Write", str(named / "README.md"))
    assert not _permitted("repo-audit", "Edit", str(named / "README.md"))


@pytest.mark.parametrize("name", sorted(JOBS))
def test_no_rule_uses_the_write_path_form(name: str) -> None:
    """`Write(path)` matches nothing in Claude Code, so an allow is dead and a deny protects nothing."""
    opts = build_options(JOBS[name], Path("/repo"))
    rules = [*opts["allowed_tools"], *opts["disallowed_tools"]]
    assert not [r for r in rules if r.startswith("Write(")]


def test_read_only_jobs_have_no_write_tools() -> None:
    for name in ("wiki-weekly", "weekly"):
        assert not {"Write", "Edit"} & set(JOBS[name].allowed_tools)


def test_prompts_are_existing_skills() -> None:
    skills = Path(__file__).parents[2] / ".claude" / "skills"
    for job in JOBS.values():
        if job.prompt:
            assert (skills / job.prompt.lstrip("/") / "SKILL.md").is_file()


def test_dry_run_prints_plan(capsys: pytest.CaptureFixture[str]) -> None:
    assert run_job("feeds-ingest", dry_run=True, cwd=Path("/repo")) == 0
    out = capsys.readouterr().out
    assert "scrape feeds" in out and "/learn" in out and "dontAsk" in out


def test_list_and_unknown(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["list"]) == 0
    assert "wiki-weekly" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        main(["nope"])


def test_agent_runs_without_the_session_marker(monkeypatch: pytest.MonkeyPatch) -> None:
    import os

    monkeypatch.setenv("CLAUDECODE", "1")
    with without_session_marker():
        assert "CLAUDECODE" not in os.environ
    assert os.environ["CLAUDECODE"] == "1"  # put back for the caller


def test_session_marker_helper_is_harmless_when_unset(monkeypatch: pytest.MonkeyPatch) -> None:
    import os

    monkeypatch.delenv("CLAUDECODE", raising=False)
    with without_session_marker():
        assert "CLAUDECODE" not in os.environ
    assert "CLAUDECODE" not in os.environ


def test_denied_calls_name_the_tool_and_hide_private_paths() -> None:
    long_command = "git diff " + "x" * 400
    rows = denied_calls(
        [
            {"tool_name": "Bash", "tool_use_id": "t1", "tool_input": {"command": long_command}},
            {"tool_name": "Read", "tool_input": {"file_path": "data/wiki/private/meta/x.md"}},
            "not a dict",
        ]
    )
    assert [r["tool"] for r in rows] == ["Bash", "Read", "?"]
    assert rows[0]["input"].startswith('{"command": "git diff xxx')
    assert len(rows[0]["input"]) == 200 and rows[0]["input"].endswith("...")
    assert "private" not in rows[1]["input"].replace("<private path>", "")
    assert "meta/x.md" not in rows[1]["input"]
    assert denied_calls(None) == []


def test_a_run_writes_a_start_row_then_an_end_row(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    import json
    import os
    import types

    import librarian.jobs.runner as runner

    monkeypatch.setattr(runner, "get_settings", lambda: types.SimpleNamespace(logs_dir=tmp_path))
    monkeypatch.setattr(
        runner, "JOBS", {"t": Job(description="t", commands=(("true",),), prompt=None)}
    )
    assert run_job("t", cwd=tmp_path) == 0
    rows = [json.loads(line) for line in (tmp_path / "jobs.jsonl").read_text().splitlines()]
    assert [r["job"] for r in rows] == ["t", "t"]
    assert rows[0]["event"] == "start" and rows[0]["pid"] == os.getpid() and "time" in rows[0]
    assert rows[1]["ok"] is True and "event" not in rows[1]


def _one_job(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, command: tuple[str, ...]) -> None:
    import types

    import librarian.jobs.runner as runner

    monkeypatch.setattr(runner, "get_settings", lambda: types.SimpleNamespace(logs_dir=tmp_path))
    monkeypatch.setattr(
        runner, "JOBS", {"t": Job(description="t", commands=(command,), prompt=None)}
    )


def _rows(tmp_path: Path) -> list[dict]:
    import json

    return [json.loads(line) for line in (tmp_path / "jobs.jsonl").read_text().splitlines()]


def test_a_second_start_of_a_running_job_is_refused(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capfd: pytest.CaptureFixture[str]
) -> None:
    """Two real processes: the first holds the lock inside a slow command, the second is refused
    without running anything, and once the first ends the job starts again."""
    import subprocess
    import sys
    import time

    from librarian.jobs.runner import ALREADY_RUNNING

    first = subprocess.Popen(
        [
            sys.executable,
            "-c",
            "import sys, types\n"
            "from pathlib import Path\n"
            "import librarian.jobs.runner as r\n"
            "logs = Path(sys.argv[1])\n"
            "r.get_settings = lambda: types.SimpleNamespace(logs_dir=logs)\n"
            "r.JOBS = {'t': r.Job(description='t', commands=(('sleep', '30'),), prompt=None)}\n"
            "sys.exit(r.run_job('t', cwd=logs))\n",
            str(tmp_path),
        ]
    )
    lock = tmp_path / "locks" / "t.pid"
    try:
        deadline = time.monotonic() + 20
        while not (lock.is_file() and lock.read_text().strip()) and time.monotonic() < deadline:
            time.sleep(0.05)
        assert lock.read_text().strip() == str(first.pid)

        _one_job(monkeypatch, tmp_path, ("false",))  # would exit 1 if it ever ran
        assert run_job("t", cwd=tmp_path) == ALREADY_RUNNING
        assert f"already running (pid {first.pid})" in capfd.readouterr().err
        refused = _rows(tmp_path)[-1]
        assert (refused["event"], refused["running_pid"]) == ("refused", first.pid)
        assert lock.read_text().strip() == str(first.pid), "the refused start left the lock alone"
    finally:
        first.kill()
        first.wait()

    _one_job(monkeypatch, tmp_path, ("true",))
    assert run_job("t", cwd=tmp_path) == 0  # the killed holder's lock is stale now
    assert not lock.exists()


def test_a_stale_pid_is_taken_over_and_logged(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    import subprocess

    dead = subprocess.Popen(["true"])
    dead.wait()
    lock = tmp_path / "locks" / "t.pid"
    lock.parent.mkdir()
    lock.write_text(str(dead.pid))

    _one_job(monkeypatch, tmp_path, ("true",))
    assert run_job("t", cwd=tmp_path) == 0
    events = [r.get("event") for r in _rows(tmp_path)]
    assert events == ["lock_takeover", "start", None]
    assert _rows(tmp_path)[0]["stale_pid"] == dead.pid
    assert not lock.exists(), "the lock is released when the run ends"


def test_an_unreadable_lockfile_is_taken_over_and_a_failed_run_releases_it(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    lock = tmp_path / "locks" / "t.pid"
    lock.parent.mkdir()
    lock.write_text("not a pid")
    _one_job(monkeypatch, tmp_path, ("false",))
    assert run_job("t", cwd=tmp_path) == 1
    assert not lock.exists()


def test_a_dry_run_takes_no_lock(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    _one_job(monkeypatch, tmp_path, ("true",))
    assert run_job("t", dry_run=True, cwd=tmp_path) == 0
    assert not (tmp_path / "locks").exists()
