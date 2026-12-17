"""The third-party register stays true: uncleared material never grows or comes back."""

import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
COURSES = ROOT / "data" / "courses"
REGISTER = COURSES / "THIRD_PARTY.md"
UNCLEARED_ROW = re.compile(
    r"^\| `(?P<path>[^`]+)` \| (?P<files>\d+) \| (?P<upstream>[^|]+) \|.*\| not cleared \|$", re.M
)
REWRITTEN_ROW = re.compile(r"^\| `(?P<path>[^`]+)` \| (?P<upstream>https://[^|]+) \| [^|]*→", re.M)
LICENSED_ROW = re.compile(r"^\| `(?P<path>[^`]+)` \| http", re.M)


def _tracked() -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "-z", "--", "data/courses"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0 or not result.stdout:
        pytest.skip("not a git checkout")
    return [path.removeprefix("data/courses/") for path in result.stdout.split("\0") if path]


def _uncleared() -> dict[str, tuple[int, str]]:
    text = REGISTER.read_text(encoding="utf-8")
    return {m["path"]: (int(m["files"]), m["upstream"]) for m in UNCLEARED_ROW.finditer(text)}


def test_uncleared_folders_never_grow() -> None:
    tracked = _tracked()
    grown = {}
    for folder, (recorded, _) in _uncleared().items():
        count = sum(path.startswith(folder) for path in tracked)
        assert count, f"{folder} has no tracked files: remove its row from THIRD_PARTY.md"
        if count > recorded:
            grown[folder] = (recorded, count)
    assert not grown, f"new files in folders no licence covers (recorded, now): {grown}"


def test_lessons_never_copy_from_unlicensed_upstreams() -> None:
    uncleared = _uncleared()
    cells = [cell for _, cell in uncleared.values()]
    rewritten = REWRITTEN_ROW.findall(REGISTER.read_text(encoding="utf-8"))
    cells += [cell for _, cell in rewritten]
    upstreams = {url for cell in cells for url in re.findall(r"https://[^\s,|]+", cell)}
    assert upstreams, "THIRD_PARTY.md names no unlicensed upstream: the row format changed"
    names = "|".join(map(re.escape, sorted(upstreams)))
    pattern = re.compile(rf"^url: (?:{names})\b|adapted from[^\n]*(?:{names})\b", re.M | re.I)
    stray = [
        path
        for path in _tracked()
        if path.endswith(".md")
        and not path.startswith(tuple(uncleared))
        and path != "THIRD_PARTY.md"
        and (COURSES / path).is_file()
        and pattern.search((COURSES / path).read_text(encoding="utf-8"))
    ]
    assert not stray, f"taken from an unlicensed upstream but not in THIRD_PARTY.md: {stray}"


def test_every_vendored_licence_is_registered() -> None:
    licensed = tuple(m["path"] for m in LICENSED_ROW.finditer(REGISTER.read_text(encoding="utf-8")))
    licences = [
        path for path in _tracked() if Path(path).name.upper().startswith(("LICENSE", "LICENCE"))
    ]
    assert licences
    stray = [path for path in licences if not path.startswith(licensed)]
    assert not stray, f"vendored folder missing from THIRD_PARTY.md: {stray}"
