"""Codemap content hashing and git state.

Change tracking lives in the DB (``files.content_hash``), not in a separate manifest
file: a second store could drift from the DB (deleting one left the index empty forever)
and rewriting it per file was O(n^2). This module provides the hash, and the checkout's commit
and dirty flag that the `repos` row records (see `git_state`).
"""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path


def file_hash(path: Path) -> str:
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    return f"sha256:{h[:16]}"


GIT_TIMEOUT_S = 15


def git_state(root: Path) -> tuple[str | None, bool | None]:
    """(HEAD commit, dirty) of the checkout at `root`; (None, None) when it is not a git work
    tree or git is unavailable. Dirty means any modified, staged or untracked path (`status
    --porcelain`), so a clean tree at a known commit is fully described by the commit."""

    def git(*args: str) -> str | None:
        try:
            proc = subprocess.run(
                ["git", "-C", str(root), *args],
                capture_output=True,
                text=True,
                timeout=GIT_TIMEOUT_S,
                check=False,
            )
        except (OSError, subprocess.SubprocessError):
            return None
        return proc.stdout if proc.returncode == 0 else None

    head = git("rev-parse", "HEAD")
    status = git("status", "--porcelain")
    if head is None or status is None:
        return None, None
    return head.strip(), bool(status.strip())
