#!/usr/bin/env python3
"""Check the quiz files of the modules: multiple-choice questions and worked problems.

    librarian courses check quiz [path ...]      paths are under data/courses/ (default: everything)

Reads every public `<course>/<module>/_quiz.md` (never data/courses/private/). Exit 1 on any problem.
Warnings print after the problems and never change the exit code: a question whose answer is the
single longest option by more than 20% (characters). Option order is not checked: both viewers shuffle.
A question needs a prompt, two or more distinct options, an answer that is one of them, an id made of
letters, digits, `.`, `_` and `-` (given, or the hash of the prompt) that no other question in the file
uses, and, when it names a `lesson`, a lesson of the same module. A question with no `options` is a
worked problem: its answer must be a number, and `tolerance`, when given, a number of 0 or more.
`depth`, when given, is intro, core, deep or technique, and `subject`, when given, is a public course.
Whether the answer is right is a judgement for the drill-reviewer agent, not this script.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from librarian.courses import quiz
from librarian.courses.checks.common import PRIVATE, default_root, public_files


def module_lessons(root: Path, module_dir: Path) -> set[str]:
    """Ids (path under `root`, no `.md`) of the lessons a module's quiz may point at."""
    return {
        p.relative_to(root).with_suffix("").as_posix()
        for p in module_dir.rglob("*.md")
        if not p.name.startswith("_") and "private" not in p.relative_to(module_dir).parts
    }


def course_names(root: Path) -> set[str]:
    """The public courses: what a question's `subject` may name."""
    return {
        d.name for d in root.iterdir() if d.is_dir() and d.name != PRIVATE and d.name[0] not in "._"
    }


def run(root: Path, paths: Sequence[str]) -> tuple[int, list[str]]:
    """(quiz files checked, "path: problem" lines) for the public quiz files under `paths`."""
    files = 0
    lines: list[str] = []
    subjects = course_names(root)
    for path in public_files(root, *paths):
        target = root / path
        if target.name != quiz.QUIZ_FILE or not target.is_file():
            continue
        files += 1
        lessons = module_lessons(root, target.parent)
        lines += [f"{path}: {p}" for p in quiz.problems_in(target, lessons, subjects)]
    return files, lines


def warnings(root: Path, paths: Sequence[str]) -> list[str]:
    """ "path: warning" lines for the public quiz files under `paths` (see `quiz.warnings_in`)."""
    out: list[str] = []
    for path in public_files(root, *paths):
        target = root / path
        if target.name == quiz.QUIZ_FILE and target.is_file():
            out += [f"{path}: {w}" for w in quiz.warnings_in(target)]
    return out


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="librarian courses check quiz",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("paths", nargs="*", default=[])
    parser.add_argument(
        "--root", type=Path, default=None, help="courses dir (default: data/courses)"
    )
    args = parser.parse_args(argv)
    root = (args.root or default_root()).resolve()
    paths = [p.removeprefix("data/courses/") for p in args.paths]
    files, lines = run(root, paths)
    warned = warnings(root, paths)
    print("\n".join(lines))
    print("\n".join(f"WARNING {w}" for w in warned))
    print(f"quiz-check: {files} files, {len(lines)} problems, {len(warned)} warnings")
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main())
