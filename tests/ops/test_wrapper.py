"""The ./librarian wrapper: syntax, argument handling and the commands it would run (dry run)."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
WRAPPER = ROOT / "librarian"


def _run(*args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    import os

    return subprocess.run(
        ["bash", str(WRAPPER), *args],
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={**os.environ, "LIBRARIAN_IMAGE": "", **(env or {})},
        check=False,
    )


def test_wrapper_is_valid_bash_and_executable() -> None:
    assert subprocess.run(["bash", "-n", str(WRAPPER)], check=False).returncode == 0
    assert WRAPPER.stat().st_mode & 0o111


def test_no_command_and_unknown_command_exit_2() -> None:
    assert _run().returncode == 2
    r = _run("frobnicate")
    assert r.returncode == 2 and "unknown command" in r.stderr


def test_help_lists_every_verb() -> None:
    out = _run("help").stdout
    for verb in ("start", "stop", "status", "logs", "backup", "restore", "upgrade", "content push"):
        assert verb in out


def test_host_start_never_builds() -> None:
    out = _run("--dry-run", "start").stdout
    assert "up -d --no-build" in out and "--build " not in out
    assert "docker-compose.local.yml" not in out


def test_local_start_uses_the_local_file_and_builds() -> None:
    out = _run("--local", "--dry-run", "start").stdout
    assert "-f docker-compose.yml -f docker-compose.local.yml up -d --build librarian" in out


def test_backup_runs_in_the_backup_service() -> None:
    out = _run("--dry-run", "backup").stdout
    assert "run --rm backup librarian ops backup" in out


def test_restore_requires_object_and_identity() -> None:
    assert _run("--dry-run", "restore").returncode == 2
    r = _run("--dry-run", "restore", "latest")
    assert r.returncode == 2 and "--identity" in r.stderr
    assert _run("--dry-run", "restore", "latest", "--bogus").returncode == 2


def test_restore_fences_stops_api_first_and_passes_replace() -> None:
    out = _run("--dry-run", "restore", "latest", "--identity", "/tmp/k.txt", "--replace").stdout
    lines = [ln for ln in out.splitlines() if ln.startswith("+ docker")]
    assert lines[0].endswith("stop librarian")
    assert "ops restore latest --identity /run/age-identity --replace" in lines[1]
    assert lines[2].endswith("up -d --no-build librarian")


def test_upgrade_checks_the_database_then_gates_on_a_backup_before_pulling() -> None:
    out = _run(
        "--dry-run", "upgrade", "sha-abc", env={"LIBRARIAN_IMAGE": "ghcr.io/me/librarian:sha-old"}
    ).stdout
    lines = [ln for ln in out.splitlines() if ln.startswith("+ docker")]
    assert lines[0].endswith("backup librarian db check")  # read-only, before anything changes
    assert "ops upgrade ghcr.io/me/librarian:sha-abc" in lines[1]
    assert lines[2].endswith("pull librarian")
    assert lines[3].endswith("up -d --no-build")


FAKE_DOCKER = """#!/bin/sh
# Stands in for docker: logs the image and arguments; /readyz (compose exec) fails on a "bad" image.
echo "$LIBRARIAN_IMAGE|$*" >> "$FAKE_DOCKER_LOG"
case "$*" in *"up -d"*) echo "$LIBRARIAN_IMAGE|${LIBRARIAN_DB_AHEAD_OK:-unset}" >> "$FAKE_DOCKER_LOG.ahead" ;; esac
case "$*" in *"db check"*) [ -z "$FAKE_DB_CHECK_FAIL" ] || exit 1 ;; esac
case "$*" in *" exec "*) case "$LIBRARIAN_IMAGE" in *bad*) exit 1 ;; esac ;; esac
exit 0
"""


def _real_upgrade(
    tmp_path: Path, tag: str, image: str = ""
) -> tuple[subprocess.CompletedProcess[str], list[str]]:
    """Run `upgrade` for real (no dry run) on a copy of the wrapper, with a fake docker on PATH."""
    import os
    import shutil

    wrapper = tmp_path / "librarian"
    if not wrapper.exists():
        shutil.copy(WRAPPER, wrapper)
        (tmp_path / "bin").mkdir()
        docker = tmp_path / "bin" / "docker"
        docker.write_text(FAKE_DOCKER)
        docker.chmod(0o755)
    log = tmp_path / "docker.log"
    log.unlink(missing_ok=True)
    (tmp_path / "docker.log.ahead").unlink(missing_ok=True)
    result = subprocess.run(
        ["bash", str(wrapper), "upgrade", tag],
        capture_output=True,
        text=True,
        check=False,
        env={
            **os.environ,
            "PATH": f"{tmp_path / 'bin'}{os.pathsep}{os.environ['PATH']}",
            "FAKE_DOCKER_LOG": str(log),
            "LIBRARIAN_IMAGE": image,
            "LIBRARIAN_READY_TIMEOUT": "0",
            "LIBRARIAN_MODE": "host",
            "LIBRARIAN_DRY_RUN": "0",
            "LIBRARIAN_STACK": "",
            "LIBRARIAN_BACKUP_URL": "",
        },
    )
    return result, log.read_text().splitlines()


def test_upgrade_to_an_image_that_never_gets_ready_goes_back_to_the_old_one(
    tmp_path: Path,
) -> None:
    old, bad = "ghcr.io/me/librarian:sha-old", "ghcr.io/me/librarian:sha-bad"
    r, log = _real_upgrade(tmp_path, "sha-bad", image=old)
    assert r.returncode == 1
    assert f"{old} is serving again" in r.stderr and "ROLLBACK FAILED" not in r.stderr
    # The backup gate ran on the old image before anything was pulled.
    assert log[0].startswith(f"{old}|") and log[0].endswith("librarian db check")
    assert log[1].startswith(f"{old}|") and f"ops upgrade {bad}" in log[1]
    assert log[2].startswith(f"{bad}|") and log[2].endswith("pull librarian")
    ups = [line.split("|")[0] for line in log if line.endswith("up -d --no-build")]
    assert ups == [bad, old]  # the last `up` is the old image
    assert log[-1].startswith(f"{old}|") and " exec " in log[-1]  # and it answered /readyz
    assert not (tmp_path / ".ops" / "image").exists()  # the failed tag is never recorded
    # Only the rollback `up` carries the "database is ahead" flag; the upgrade itself must not.
    ahead = (tmp_path / "docker.log.ahead").read_text().splitlines()
    assert ahead == [f"{bad}|unset", f"{old}|1"]


def test_upgrade_stops_before_the_backup_when_the_database_check_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("FAKE_DB_CHECK_FAIL", "1")
    old = "ghcr.io/me/librarian:sha-old"
    r, log = _real_upgrade(tmp_path, "sha-new", image=old)
    assert r.returncode == 3 and "database check failed" in r.stderr
    assert len(log) == 1 and log[0].endswith("librarian db check")  # no backup, no pull, no up
    assert not (tmp_path / ".ops" / "image").exists()


def test_upgrade_records_the_two_previous_tags(tmp_path: Path) -> None:
    repo = "ghcr.io/me/librarian"
    for tag in ("sha-1", "sha-2", "sha-3"):
        r, _ = _real_upgrade(tmp_path, f"{repo}:{tag}")
        assert r.returncode == 0, r.stderr
    state = tmp_path / ".ops"
    assert (state / "image").read_text().strip() == f"{repo}:sha-3"
    assert (state / "image.prev").read_text().strip() == f"{repo}:sha-2"
    assert (state / "image.prev2").read_text().strip() == f"{repo}:sha-1"


def test_upgrade_is_refused_locally_and_needs_a_tag() -> None:
    assert _run("--local", "--dry-run", "upgrade", "sha-1").returncode == 2
    assert _run("--dry-run", "upgrade").returncode == 2


def test_content_push_maps_to_the_guarded_script() -> None:
    out = _run("--dry-run", "content", "push").stdout
    assert "+ scripts/deploy-content.sh" in out
    assert _run("--dry-run", "content").returncode == 2
    script = (ROOT / "scripts" / "deploy-content.sh").read_text()
    assert "private/" in script  # the guard the wrapper relies on is still there


@pytest.mark.skipif(
    subprocess.run(["which", "shellcheck"], capture_output=True).returncode != 0,
    reason="no shellcheck",
)
def test_wrapper_passes_shellcheck() -> None:
    assert subprocess.run(["shellcheck", str(WRAPPER)], check=False).returncode == 0
