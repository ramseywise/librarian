"""scripts/check_stale_shas.py against a throwaway repository (never this repo's history)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "check_stale_shas.py"
GIT_ENV = [
    "-c",
    "user.name=t",
    "-c",
    "user.email=t@example.invalid",
    "-c",
    "commit.gpgsign=false",
    "-c",
    "tag.gpgsign=false",
]


def git(repo: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", *GIT_ENV, "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return proc.stdout.strip()


def run(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--repo", str(repo), *args],
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.fixture()
def repo(tmp_path: Path) -> tuple[Path, str]:
    r = tmp_path / "repo"
    r.mkdir()
    git(r, "init", "-q")
    (r / "seed.txt").write_text("seed\n")
    git(r, "add", "seed.txt")
    git(r, "commit", "-q", "-m", "the seed commit")
    full = git(r, "rev-parse", "HEAD")
    short = full[:7]
    # Make sure the fixture tokens are SHA-shaped (a letter and a digit), whatever the hash.
    if not (any(c.isalpha() for c in short) and any(c.isdigit() for c in short)):
        git(r, "commit", "-q", "--allow-empty", "-m", "retry the seed commit")
        full = git(r, "rev-parse", "HEAD")
        short = full[:7]
    if not (any(c.isalpha() for c in short) and any(c.isdigit() for c in short)):
        pytest.skip("hash prefix is all letters or all digits; rerun")
    (r / "docs").mkdir()
    (r / "docs" / "a.md").write_text(f"see commit {full} for the fix\nand {short}\nnothing here\n")
    (r / "docs" / "b.md").write_text("pin: actions/checkout@" + "ab12" * 10 + "\ncolour #deadb33\n")
    (r / "plain.md").write_text("word abcdefgh and 1234567 and deadbeef\n")
    (r / "private").mkdir()
    (r / "private" / "p.md").write_text(f"secret {full}\n")
    (r / "data" / "raw").mkdir(parents=True)
    (r / "data" / "raw" / "r.md").write_text(f"raw {full}\n")
    (r / "uv.lock").write_text(f"lock {full}\n")
    (r / "blob.bin").write_bytes(b"\0\1\2" + full.encode())
    git(r, "add", "-f", ".")
    git(r, "commit", "-q", "-m", "add files")
    return r, full


def test_reports_resolving_commits_only(repo: tuple[Path, str]) -> None:
    r, full = repo
    proc = run(r)
    assert proc.returncode == 1
    out = proc.stdout
    assert f"docs/a.md:1: {full}" in out
    assert f"docs/a.md:2: {full[:7]}" in out
    assert "the seed commit" in out
    assert "2 reference(s), 2 distinct SHA(s), 1 file(s)" in out
    for ignored in ("docs/b.md", "plain.md", "private/", "data/raw", "uv.lock", "blob.bin"):
        assert ignored not in out


def test_json_output(repo: tuple[Path, str]) -> None:
    r, full = repo
    proc = run(r, "--json")
    payload = json.loads(proc.stdout)
    data = payload["findings"]
    assert payload["gitleaksignore"] == []
    assert {(d["path"], d["line"], d["full"]) for d in data} == {
        ("docs/a.md", 1, full),
        ("docs/a.md", 2, full),
    }
    assert data[0]["subject"] == "the seed commit"


def test_gitleaksignore_entries_listed_separately(tmp_path: Path) -> None:
    r = tmp_path / "ig"
    r.mkdir()
    git(r, "init", "-q")
    (r / "x.md").write_text("nothing quoted\n")
    git(r, "add", "x.md")
    git(r, "commit", "-q", "-m", "x")
    full = git(r, "rev-parse", "HEAD")
    gone = "0123456789abcdef0123456789abcdef01234567"
    (r / ".gitleaksignore").write_text(
        f"# a comment\n{full}:lib/x.js:generic-api-key:26\n{gone}:lib/y.js:some-rule:3\n"
        "plain/path.py:generic-api-key:4\n"
    )
    git(r, "add", ".gitleaksignore")
    git(r, "commit", "-q", "-m", "ignore")
    proc = run(r)
    assert proc.returncode == 1
    assert f".gitleaksignore:2: {full} lib/x.js generic-api-key" in proc.stdout
    assert "1 entr(ies) to delete" in proc.stdout
    assert gone not in proc.stdout
    assert "reference(s)" not in proc.stdout  # not double-counted as an ordinary quote


def test_clean_repo_exits_zero(tmp_path: Path) -> None:
    r = tmp_path / "clean"
    r.mkdir()
    git(r, "init", "-q")
    (r / "x.md").write_text("no hashes, only abcdef words\n")
    git(r, "add", "x.md")
    git(r, "commit", "-q", "-m", "x")
    proc = run(r)
    assert proc.returncode == 0
    assert "ok" in proc.stdout


def test_not_a_repo_exits_two(tmp_path: Path) -> None:
    proc = run(tmp_path)
    assert proc.returncode == 2
    assert "ERROR" in proc.stderr


def test_usage_errors_exit_two(repo: tuple[Path, str]) -> None:
    r, _ = repo
    assert run(r, "--after").returncode == 2
    assert run(r, "--known", "x.json").returncode == 2


def test_missing_known_file_exits_two(repo: tuple[Path, str], tmp_path: Path) -> None:
    r, _ = repo
    assert run(r, "--after", "--known", str(tmp_path / "nope.json")).returncode == 2


def test_save_then_after_round_trip(repo: tuple[Path, str], tmp_path: Path) -> None:
    r, full = repo
    saved = tmp_path / "shas.json"
    assert run(r, "--save", str(saved)).returncode == 1
    assert set(json.loads(saved.read_text())["tokens"]) == {full, full[:7]}

    # Still written in the tree: --after reports it, without needing it to resolve.
    proc = run(r, "--after", "--known", str(saved))
    assert proc.returncode == 1
    assert f"docs/a.md:1: {full}" in proc.stdout

    # Replace the quotes, as the owner will: now nothing remains.
    (r / "docs" / "a.md").write_text("see the changelog\n")
    git(r, "add", "docs/a.md")
    git(r, "commit", "-q", "-m", "drop the quotes")
    proc = run(r, "--after", "--known", str(saved))
    assert proc.returncode == 0
    assert "none of the saved SHAs remain" in proc.stdout


STEPS = SCRIPT.with_name("history-rewrite-steps.sh")


def test_rewrite_script_without_step_only_prints_help(tmp_path: Path) -> None:
    r = tmp_path / "r"
    r.mkdir()
    git(r, "init", "-q")
    (r / "f.txt").write_text("x\n")
    git(r, "add", "f.txt")
    git(r, "commit", "-q", "-m", "x")
    before = (git(r, "for-each-ref"), git(r, "status", "--porcelain"), git(r, "tag"))
    proc = subprocess.run(["bash", str(STEPS)], cwd=r, capture_output=True, text=True, check=False)
    assert proc.returncode == 0
    assert "WHAT IT DOES NOT REMOVE" in proc.stdout
    assert "refs/pull/N/head" in proc.stdout
    after = (git(r, "for-each-ref"), git(r, "status", "--porcelain"), git(r, "tag"))
    assert before == after


def test_rewrite_script_rejects_unknown_step_and_guards_push(tmp_path: Path) -> None:
    r = tmp_path / "r"
    r.mkdir()
    git(r, "init", "-q")
    bad = subprocess.run(["bash", str(STEPS), "nope"], cwd=r, capture_output=True, text=True)
    assert bad.returncode != 0
    env = {"PATH": __import__("os").environ["PATH"], "HOME": str(tmp_path)}
    push = subprocess.run(
        ["bash", str(STEPS), "push"],
        cwd=r,
        capture_output=True,
        text=True,
        env=env,
        stdin=subprocess.DEVNULL,
    )
    assert push.returncode != 0
    assert "I_HAVE_A_VERIFIED_BACKUP" in push.stderr


def test_support_request_step_prints_text_only(tmp_path: Path) -> None:
    proc = subprocess.run(
        ["bash", str(STEPS), "support-request"], cwd=tmp_path, capture_output=True, text=True
    )
    assert proc.returncode == 0
    assert "<owner>/<repo>" in proc.stdout
    assert "refs/pull/" in proc.stdout
    assert "ramseywise" not in proc.stdout
