"""Refuse to move `latest` backwards: the release it names must be an ancestor of the one publishing.

Usage (content-release.yml, publish job, before `latest` is written):

    python3 scripts/check_release_ancestry.py --current "$(cat current-latest)" --publishing "$GITHUB_SHA"

`--current` is the text of the bucket's present `latest` (`content-<sha12>`), empty when there is
none yet (the first release passes). Exit 0 when the commit it names is an ancestor of (or equal
to) `--publishing`; exit 1 when it is newer, diverged, or not in this clone (unknown is refused,
not guessed). `--force` passes anyway, loudly. Stdlib only: the publish job has no Python project.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

_NAME = re.compile(r"^content-([0-9a-f]{7,40})$")


def current_sha(text: str) -> str | None:
    """The commit prefix a `latest` file names; None for an empty file. ValueError on anything else."""
    text = text.strip()
    if not text:
        return None
    m = _NAME.match(text)
    if not m:
        raise ValueError(f"`latest` holds {text!r}, not content-<sha>")
    return m.group(1)


def check(current: str, publishing: str, repo: Path, *, force: bool = False) -> tuple[int, str]:
    """(exit code, message)."""
    try:
        sha = current_sha(current)
    except ValueError as e:
        return (0, f"FORCED: {e}") if force else (1, f"refused: {e}")
    if sha is None:
        return 0, "no current release: first publish"
    # `sha` matched ^[0-9a-f]{7,40}$ above, so a hostile `latest` cannot be read as a git flag.
    probe = subprocess.run(
        ["git", "-C", str(repo), "merge-base", "--is-ancestor", f"{sha}^{{commit}}", publishing],
        capture_output=True,
        text=True,
        check=False,
    )
    if probe.returncode == 0:
        return 0, f"ok: {sha} is an ancestor of {publishing[:12]}"
    reason = (
        f"{sha} is not an ancestor of {publishing[:12]}"
        if probe.returncode == 1
        else f"{sha} is not a commit in this clone ({probe.stderr.strip()})"
    )
    if force:
        return 0, f"FORCED: {reason}"
    return 1, f"refused: {reason}; rerun with force to publish anyway"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--current", required=True, help="text of the bucket's `latest` (may be empty)")
    ap.add_argument("--publishing", required=True, help="commit being published")
    ap.add_argument("--repo", type=Path, default=Path("."))
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args(argv)
    code, message = check(args.current, args.publishing, args.repo, force=args.force)
    print(message, file=sys.stderr if code else sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
