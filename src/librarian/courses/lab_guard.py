"""Runs one lab command and takes it down if the process that asked for it dies.

`LocalRunner` starts this file by path (`python -I lab_guard.py uv run ...`), in the lab's
cleaned environment, and holds the write end of its stdin without ever writing to it. Standard
input therefore reaches end-of-file only when that process is gone, however it went (`kill -9`
included). Then this kills its whole process group, which is the lab and everything it started,
and itself. Without it a lab would run on, unbounded, with nobody left to enforce the time limit.

While the runner lives, nothing changes: the lab inherits stdout and stderr, the runner still
kills the group on a timeout or a closed stream, and this exits the way the lab did (the same
code, or the same signal).

Standard library only, and never imported by the package: it runs in the lab's environment.
"""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import threading


def _die_with_parent() -> None:
    with open(0, "rb", closefd=False) as parent:
        parent.read()  # returns at end-of-file: the runner's process is gone
    os.killpg(0, signal.SIGKILL)


def main(argv: list[str]) -> int:
    if not argv:
        return 2
    try:
        child = subprocess.Popen(argv, stdin=subprocess.DEVNULL)
    except OSError as e:
        sys.stderr.write(f"{argv[0]}: {e}\n")
        return 127
    threading.Thread(target=_die_with_parent, daemon=True).start()
    code = child.wait()
    if code < 0:  # the lab died of a signal: die of the same one, so the runner reports it
        signal.signal(-code, signal.SIG_DFL)
        os.kill(os.getpid(), -code)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
