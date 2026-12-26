#!/usr/bin/env python3
"""Rerun note code fences marked runnable and compare their stdout with the text block that follows.

    librarian courses check fences [PATH]

Opt-in per fence, by the info string:

    ```python run             executed; its stdout must equal the ```text block right after it
    ```python run nocompare   executed (must exit 0) but the output is not compared, for timings

Each fence runs in a fresh temporary directory with `sys.executable` and a time limit. Trailing
whitespace on each line and trailing blank lines are ignored in the comparison. A mismatch, a
missing following text block, a non-zero exit or a timeout is reported as
`<note path>:<fence line>: <reason>`, and any problem makes the exit code 1. Unmarked fences are
ignored. The default scope is every note under data/courses/ outside private/; PATH narrows it.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from librarian.courses.checks.common import SKIP_DIRS, default_root, is_private, rel, resolve_arg

OPEN = re.compile(r"^(\s*)```(\S*)\s*(.*?)\s*$")


@dataclass
class Fence:
    line: int  # 1-based line of the opening marker
    info: str
    code: str
    following: str | None  # the next ```text block's body, None when it is missing


def _normalise(text: str) -> str:
    lines = [ln.rstrip() for ln in text.splitlines()]
    while lines and not lines[-1]:
        lines.pop()
    return "\n".join(lines)


def _blocks(lines: list[str]) -> list[tuple[int, str, str, int, str]]:
    """Every fence as (opening line 1-based, lang, rest of info string, closing line 1-based, body)."""
    out: list[tuple[int, str, str, int, str]] = []
    i = 0
    while i < len(lines):
        m = OPEN.match(lines[i])
        if not m:
            i += 1
            continue
        j = i + 1
        while j < len(lines) and not lines[j].strip().startswith("```"):
            j += 1
        out.append((i + 1, m.group(2), m.group(3), j + 1, "\n".join(lines[i + 1 : j])))
        i = j + 1
    return out


def find_fences(text: str) -> list[Fence]:
    """The marked fences of one note, each with the text block that follows it (if any)."""
    lines = text.splitlines()
    blocks = _blocks(lines)
    fences: list[Fence] = []
    for idx, (line, lang, rest, close, body) in enumerate(blocks):
        words = rest.split()
        if lang != "python" or not words or words[0] != "run":
            continue
        following: str | None = None
        if idx + 1 < len(blocks):
            nline, nlang, _, _, nbody = blocks[idx + 1]
            if nlang == "text" and not any(ln.strip() for ln in lines[close : nline - 1]):
                following = nbody
        fences.append(Fence(line, " ".join(words), body, following))
    return fences


def run_fence(code: str, timeout: float) -> tuple[str, str | None]:
    """(stdout, problem). A non-zero exit or timeout is the problem."""
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "fence.py"
        script.write_text(code + "\n", encoding="utf-8")
        try:
            proc = subprocess.run(
                [sys.executable, str(script)],
                cwd=tmp,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return "", f"timed out after {timeout:.0f}s"
    if proc.returncode != 0:
        tail = " | ".join(proc.stderr.strip().splitlines()[-1:])
        return proc.stdout, f"exit code {proc.returncode}: {tail}"
    return proc.stdout, None


def check_note(text: str, timeout: float) -> list[tuple[int, str]]:
    """(fence line, reason) for each problem in one note."""
    problems: list[tuple[int, str]] = []
    for fence in find_fences(text):
        stdout, problem = run_fence(fence.code, timeout)
        if problem:
            problems.append((fence.line, problem))
        elif "nocompare" in fence.info.split():
            continue
        elif fence.following is None:
            problems.append((fence.line, "no ```text block follows the fence"))
        elif _normalise(stdout) != _normalise(fence.following):
            got = _normalise(stdout).splitlines()
            want = _normalise(fence.following).splitlines()
            at = next(
                (n for n, (a, b) in enumerate(zip(got, want, strict=False)) if a != b),
                min(len(got), len(want)),
            )
            g = got[at] if at < len(got) else "<end of output>"
            w = want[at] if at < len(want) else "<end of block>"
            problems.append(
                (fence.line, f"output differs at line {at + 1}: printed {w!r}, actual {g!r}")
            )
    return problems


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="librarian courses check fences", description=(__doc__ or "").splitlines()[0]
    )
    ap.add_argument("path", nargs="?", help="a note or folder; default: all of data/courses/")
    ap.add_argument("--timeout", type=float, default=30, help="seconds allowed for each fence")
    args = ap.parse_args(argv)

    root = default_root()
    base = resolve_arg(args.path, root) if args.path else root
    if not base.exists() or is_private(base, root):
        print(f"no such path: {args.path}")
        return 2
    notes = [base] if base.is_file() else sorted(base.rglob("*.md"))
    ran = 0
    problems: list[str] = []
    for note in notes:
        if is_private(note, root) or SKIP_DIRS.intersection(note.relative_to(base.parent).parts):
            continue
        text = note.read_text(encoding="utf-8")
        if "```python run" not in text:
            continue
        ran += len(find_fences(text))
        problems += [f"{rel(note, root)}:{ln}: {why}" for ln, why in check_note(text, args.timeout)]
    print("\n".join(problems))
    print(f"{ran} runnable fences, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
