"""Handover State block (scripts/handover_state.py) and the SessionStart staleness hook."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "handover_state.py"
HOOK = REPO / ".claude" / "hooks" / "handover-stale.sh"
OLD = 1_700_000_000  # fixed epoch for reproducible commit/mtime arithmetic


def git(repo: Path, *args: str, when: int | None = None) -> str:
    env = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null"}
    if when is not None:
        env["GIT_COMMITTER_DATE"] = env["GIT_AUTHOR_DATE"] = f"{when} +0000"
    out = subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
        capture_output=True,
        text=True,
        check=True,
        env=env,
    )
    return out.stdout.strip()


def commit(repo: Path, name: str, when: int) -> None:
    (repo / name).write_text(name)
    git(repo, "add", name)
    git(repo, "commit", "-m", name, when=when)


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    r = tmp_path / "main"
    r.mkdir()
    git(r, "init", "-b", "main")
    commit(r, "a.txt", OLD)
    return r


def state(repo: Path) -> str:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--repo", str(repo)],
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def hook(repo: Path) -> subprocess.CompletedProcess[str]:
    # Real hook wrapper, minimal env.
    return subprocess.run(
        ["bash", str(HOOK)],
        cwd=repo,
        capture_output=True,
        text=True,
        env={"PATH": os.environ["PATH"], "CLAUDE_PROJECT_DIR": str(repo)},
    )


def test_state_is_deterministic_and_matches_git(repo: Path) -> None:
    commit(repo, "b.txt", OLD + 10)
    (repo / "data" / "wiki").mkdir(parents=True)
    (repo / "data" / "wiki" / "p.md").write_text("x")
    (repo / "u.txt").write_text("x")
    git(repo, "add", "data/wiki/p.md")
    first = state(repo)
    assert first == state(repo)
    full = git(repo, "rev-parse", "HEAD")
    assert f"HEAD: {full[:7]} {full}" in first
    assert "branch: main" in first
    assert "staged (1): data/wiki/p.md" in first
    assert "untracked (1): u.txt" in first
    assert "touched under data/wiki/ and data/courses/ (1): data/wiki/p.md" in first
    assert first.startswith("## State (generated)\n```text\n")


def test_state_lists_other_worktrees(repo: Path, tmp_path: Path) -> None:
    wt = tmp_path / "wt"
    git(repo, "worktree", "add", "-b", "feat/x", str(wt))
    out = state(repo)
    assert f"worktree: {wt.resolve()} feat/x" in out or f"worktree: {wt} feat/x" in out


def test_write_replaces_only_the_block(repo: Path) -> None:
    handover = repo / ".claude" / "notes" / "handover.md"
    handover.parent.mkdir(parents=True)
    handover.write_text("## Session A\nnarrative\n")
    for _ in range(2):
        subprocess.run([sys.executable, str(SCRIPT), "--repo", str(repo), "--write"], check=True)
    text = handover.read_text()
    assert text.startswith("## State (generated)")
    assert text.count("## State (generated)") == 1
    assert text.endswith("## Session A\nnarrative\n")
    assert str(handover.relative_to(repo)) not in text  # the handover never lists itself


def test_hook_warns_when_two_commits_newer(repo: Path) -> None:
    handover = repo / ".claude" / "notes" / "handover.md"
    handover.parent.mkdir(parents=True)
    handover.write_text("x")
    os.utime(handover, (OLD + 10, OLD + 10))
    commit(repo, "b.txt", OLD + 4000)
    commit(repo, "c.txt", OLD + 5000)
    res = hook(repo)
    assert res.returncode == 0
    assert "older than HEAD by 2 commits" in res.stdout
    assert "## State (generated)" in res.stdout
    assert (repo / "logs" / "handover-hook.log").read_text().strip().endswith(", 2, 1")


def test_hook_silent_when_fresh_or_within_threshold(repo: Path) -> None:
    handover = repo / ".claude" / "notes" / "handover.md"
    handover.parent.mkdir(parents=True)
    handover.write_text("x")
    os.utime(handover, (OLD + 100, OLD + 100))
    commit(repo, "b.txt", OLD + 100 + 600)  # newer, but only 10 minutes: under the threshold
    assert hook(repo).stdout == ""
    os.utime(handover, (OLD + 9000, OLD + 9000))  # newer than HEAD
    assert hook(repo).stdout == ""


def test_hook_without_handover_prints_one_line(repo: Path) -> None:
    res = hook(repo)
    assert res.returncode == 0
    assert len(res.stdout.strip().splitlines()) == 1


def test_hook_from_worktree_reads_main_checkout(repo: Path, tmp_path: Path) -> None:
    wt = tmp_path / "wt"
    git(repo, "worktree", "add", "-b", "feat/y", str(wt))
    res = subprocess.run(
        ["bash", str(HOOK)],
        cwd=wt,
        capture_output=True,
        text=True,
        env={"PATH": os.environ["PATH"], "CLAUDE_PROJECT_DIR": str(wt)},
    )
    assert res.returncode == 0
    assert len(res.stdout.strip().splitlines()) == 1
