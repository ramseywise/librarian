"""Fail when a pytest run skipped a test that is not on the known list.

`ci / test` installs no extras, so tests behind `pytest.importorskip` skip there without anyone
seeing it. The `test-extras` CI job installs what the image installs (`--extra api --extra
observability`), writes a JUnit report and runs this script over it: a skip must match a line of
`tests/known_skips.txt` or the job fails. A line of that file that matches nothing fails too, so
the list shrinks when a skip is fixed.

Each line of the list is a regular expression searched in `<test id> | <skip reason>`, where the
test id is the JUnit `classname::name` (a module skipped as a whole has only its dotted name).
Text after ` # ` is the reason the skip is accepted; blank lines and `#` lines are ignored.

Standard library only: `uv run --no-project python scripts/check_skips.py report.xml`.
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_KNOWN = ROOT / "tests" / "known_skips.txt"


@dataclass(frozen=True)
class Skip:
    test_id: str
    reason: str

    @property
    def subject(self) -> str:
        return f"{self.test_id} | {self.reason}"


def read_skips(report: Path) -> tuple[list[Skip], int]:
    """Every skipped test case in a JUnit report, and the number of test cases read."""
    skips: list[Skip] = []
    total = 0
    for case in ET.parse(report).getroot().iter("testcase"):
        total += 1
        skipped = case.find("skipped")
        if skipped is None:
            continue
        classname, name = case.get("classname") or "", case.get("name") or ""
        test_id = f"{classname}::{name}" if classname else name
        # xfail is reported as a skip of type pytest.xfail: an expected failure, not a test that
        # never ran, so it is not this check's business.
        if skipped.get("type") == "pytest.xfail":
            continue
        skips.append(Skip(test_id, _reason(skipped)))
    return skips, total


def _reason(skipped: ET.Element) -> str:
    """The skip reason on one line.

    A module skipped while it was being collected (a module-level `importorskip`) has the message
    "collection skipped" and its real reason, `Skipped: ...`, only in the element's text.
    """
    message = " ".join((skipped.get("message") or "").split())
    if message == "collection skipped":
        found = re.search(r"Skipped: (.*?)[\"']?\)?\s*$", skipped.text or "", re.DOTALL)
        if found:
            return " ".join(found.group(1).split())
    return message


def read_known(path: Path) -> list[tuple[int, re.Pattern[str]]]:
    """The patterns of the known list, each with its line number."""
    known: list[tuple[int, re.Pattern[str]]] = []
    for number, raw in enumerate(path.read_text().splitlines(), start=1):
        line = raw.split(" # ", 1)[0].strip()
        if not line or line.startswith("#"):
            continue
        try:
            known.append((number, re.compile(line)))
        except re.error as exc:
            raise ValueError(f"{path.name}:{number}: bad pattern {line!r}: {exc}") from exc
    return known


def check(
    skips: list[Skip], known: list[tuple[int, re.Pattern[str]]], *, known_name: str
) -> list[str]:
    """One message per unknown skip and per list line that matched nothing."""
    problems: list[str] = []
    used: set[int] = set()
    for skip in skips:
        hits = [number for number, pattern in known if pattern.search(skip.subject)]
        if hits:
            used.update(hits)
        else:
            problems.append(f"unknown skip: {skip.subject}")
    for number, pattern in known:
        if number not in used:
            problems.append(
                f"{known_name}:{number}: matches no skip, delete the line: {pattern.pattern}"
            )
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("report", type=Path, help="JUnit XML written by pytest --junitxml")
    ap.add_argument("--known", type=Path, default=DEFAULT_KNOWN, help="the list of accepted skips")
    ap.add_argument("--list", action="store_true", help="print every skip and exit 0")
    args = ap.parse_args(argv)
    try:
        skips, total = read_skips(args.report)
        if args.list:
            for skip in skips:
                print(skip.subject)
            return 0
        known = read_known(args.known)
    except (OSError, ET.ParseError, ValueError) as exc:
        print(f"check_skips: {exc}", file=sys.stderr)
        return 2
    if total == 0:
        # An empty report means pytest collected nothing; "no skips" would be a false pass.
        print(f"check_skips: {args.report} holds no test cases", file=sys.stderr)
        return 2
    problems = check(skips, known, known_name=args.known.name)
    for problem in problems:
        print(problem, file=sys.stderr)
    print(f"{total} tests, {len(skips)} skipped, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
