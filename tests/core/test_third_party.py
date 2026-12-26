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
KEPT_ROW = re.compile(r"^\| `(?P<path>[^`]+)` \| (?P<files>\d+) \| ", re.M)
LICENSED_ROW = re.compile(r"^\| `(?P<path>[^`]+)` \| http", re.M)
LICENCE_PREFIXES = ("LICENSE", "LICENCE", "NOTICE", "COPYING")
COURSES_PREFIX = "data/courses/"


def _git_ls_files(*pathspec: str) -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "-z", "--", *pathspec],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0 or not result.stdout:
        pytest.skip("not a git checkout")
    return [path for path in result.stdout.split("\0") if path]


def _tracked() -> list[str]:
    """Tracked files under data/courses/, relative to it."""
    return [path.removeprefix(COURSES_PREFIX) for path in _git_ls_files("data/courses")]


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


def _licence_files(tracked: list[str]) -> list[str]:
    """Tracked licence or notice files outside any `private/` directory, never opened."""
    return [
        path
        for path in tracked
        if "private" not in Path(path).parts[:-1]
        and Path(path).name.upper().startswith(LICENCE_PREFIXES)
    ]


def unregistered_licence_folders(tracked: list[str], register: str) -> list[str]:
    """Folders holding a LICENSE, LICENSE.*, LICENCE, NOTICE or COPYING file that no register row covers.

    `tracked` is repo-relative. The repo's own licences at the root are skipped. A row's path is
    relative to data/courses/ for course material and repo-relative for anything else.
    """
    rows = [m["path"].rstrip("/") for m in LICENSED_ROW.finditer(register)]
    missing = set()
    for path in _licence_files(tracked):
        folder = str(Path(path).parent)
        if folder == ".":
            continue
        keys = {folder, folder.removeprefix(COURSES_PREFIX)}
        if not any(key == row or key.startswith(f"{row}/") for key in keys for row in rows):
            missing.add(folder)
    return sorted(missing)


def test_every_vendored_licence_is_registered() -> None:
    """Across the whole repo, not only data/courses/: a vendored folder anywhere needs a row."""
    tracked = _git_ls_files()
    assert _licence_files([p for p in tracked if p.startswith(COURSES_PREFIX)])
    stray = unregistered_licence_folders(tracked, REGISTER.read_text(encoding="utf-8"))
    assert not stray, f"vendored folder missing from THIRD_PARTY.md: {stray}"


def test_planted_licence_folder_without_a_row_fails() -> None:
    register = REGISTER.read_text(encoding="utf-8")
    new = "data/courses/ai-engineering/09-new"
    tracked = [
        "LICENSE",
        "LICENSE-CONTENT",
        "data/courses/programming/typescript/practice/type-challenges/LICENSE",
        f"{new}/assets/images/some-upstream/LICENSE",
        f"{new}/assets/images/other-upstream/NOTICE",
        f"{new}/assets/images/third-upstream/LICENSE.txt",
        f"{new}/private/assets/LICENSE",
        "app/src/vendor/some-lib/LICENSE",
        "scripts/vendored/gpl-tool/COPYING",
    ]
    assert unregistered_licence_folders(tracked, register) == [
        "app/src/vendor/some-lib",
        f"{new}/assets/images/other-upstream",
        f"{new}/assets/images/some-upstream",
        f"{new}/assets/images/third-upstream",
        "scripts/vendored/gpl-tool",
    ]


def test_licence_row_outside_courses_is_repo_relative() -> None:
    register = "| `app/src/vendor/some-lib/` | https://example.org/lib | MIT | x |\n"
    assert unregistered_licence_folders(["app/src/vendor/some-lib/LICENSE"], register) == []


def test_licence_row_covers_its_subfolders_but_not_a_sibling_prefix() -> None:
    register = "| `a/lab/` | https://example.org/lab | MIT | x |\n"
    assert unregistered_licence_folders(["a/lab/sub/LICENSE", "a/lab/NOTICE"], register) == []
    assert unregistered_licence_folders(["a/lab2/LICENSE"], register) == ["a/lab2"]


def _kept() -> dict[str, int]:
    text = REGISTER.read_text(encoding="utf-8")
    section = text.split("## Kept for now", 1)[1].split("\n## ", 1)[0]
    return {m["path"]: int(m["files"]) for m in KEPT_ROW.finditer(section)}


def test_figures_kept_for_redrawing_never_grow() -> None:
    """A row of "Kept for now" counts the tracked files it covers; the count only goes down."""
    tracked = _tracked()
    kept = _kept()
    assert kept, "THIRD_PARTY.md lists no kept figures: delete the section and this test"
    for fragment, recorded in kept.items():
        count = sum(fragment in f"/{path}" for path in tracked)
        assert count, f"{fragment} has no tracked files left: remove its row from THIRD_PARTY.md"
        assert count <= recorded, f"{fragment}: {count} tracked files, {recorded} recorded"
