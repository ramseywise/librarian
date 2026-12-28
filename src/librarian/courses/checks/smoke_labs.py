#!/usr/bin/env python3
"""Run a practice folder's labs headless, each with a time limit, and report which ones fail.

Each lab runs with `uv run --script` in a temporary copy of the folder, so charts and other output files never touch
the working tree. MPLBACKEND=Agg stops matplotlib opening windows.

The copy sits at `<scratch>/<module>/<practice>`, and the module's other folders and the course's other
modules are linked beside it, so a lab that reads `../../<other module>/practice/...` or puts a sibling
practice folder on `sys.path` finds it. Those are links to the real folders: a lab that writes into a
sibling folder writes into the working tree.

A `.py` lab with no inline script header (`# /// script`) is run with the packages its imports name, the
way a notebook is. A lab whose manifest entry says `runs_offline: false` (it needs the network or an API
key at run time) is reported as skipped unless `--include-online` is given. A lab whose manifest
entry lists `needs` (files it reads and does not make) is skipped while one of them is missing.

    librarian courses check smoke-labs data-analytics/06-applied-analyses/practice --pattern 'ch[0-9]*.py' --timeout 600

The labs themselves are not imported into data/courses/ (only their readmes are), so a folder that is not on disk
under data/courses/ is looked up in the course sources dir (COURSE_SOURCES_DIR, when set).
Folders under data/courses/private/ are refused.

Notebook-style labs (manifest `language: jupyter`, a `.md` file with python fences) run too: their python
fences are extracted (IPython magics, `!shell` lines and bare shell lines such as `ls` are stripped), written
to a scratch dir and run with the packages their imports name. An entry with `runs_offline: false` is
skipped the same way. Directory-style jupyter entries (a folder of
`.ipynb` files) are out of scope.
"""

from __future__ import annotations

import argparse
import fnmatch
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import yaml

from librarian.config import get_settings
from librarian.courses.checks.common import default_root, is_private, resolve_arg


@dataclass
class Result:
    lab: str
    status: str  # ok, FAILED, TIMEOUT or skipped
    seconds: float
    tail: str = ""


def run_lab(lab: str, cmd: list[str], cwd: Path, timeout: float) -> Result:
    """Run one command in its own process group, so a timeout also kills anything it started."""
    env = {**os.environ, "MPLBACKEND": "Agg", "PYTHONUNBUFFERED": "1"}
    start = time.monotonic()
    proc = subprocess.Popen(
        cmd,
        cwd=cwd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        start_new_session=True,
    )
    try:
        out, _ = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        out, _ = proc.communicate()
        return Result(
            lab, "TIMEOUT", time.monotonic() - start, "\n".join((out or "").splitlines()[-8:])
        )
    status = "ok" if proc.returncode == 0 else "FAILED"
    tail = "" if status == "ok" else "\n".join(out.splitlines()[-8:])
    return Result(lab, status, time.monotonic() - start, tail)


def find_folder(arg: str, root: Path, sources: Path | None) -> Path | None:
    """`arg` as given, else under the courses dir, else under the course sources dir."""
    candidates = [resolve_arg(arg, root)] + ([sources / arg] if sources else [])
    for candidate in candidates:
        if candidate.is_dir() and not is_private(candidate, root):
            return candidate
    return None


def helpers(folder: Path) -> set[str]:
    """Files the module's manifest marks as helper modules, which are imported and never run.

    The rule is the lab catalogue's (`librarian.courses.labs`): `pattern: other` with nothing in
    `demonstrates`, e.g. a `chartstyle.py` with no script header of its own. A folder with no
    readable `manifest.yaml` in it has no helpers.
    """
    try:
        data = yaml.safe_load((folder / "manifest.yaml").read_text())
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return set()
    out: set[str] = set()
    for entry in (data.get("examples") if isinstance(data, dict) else None) or []:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            continue
        if entry.get("pattern") == "other" and not entry.get("demonstrates"):
            parts = Path(entry["path"]).parts
            if len(parts) == 2 and parts[0] == folder.name:
                out.add(parts[1])
    return out


_FENCE_RE = re.compile(r"^```(?:python|py|python3)\s*$(.*?)^```\s*$", re.DOTALL | re.MULTILINE)
_SHELL_WORDS = (
    "ls|pwd|cd|cat|head|tail|mkdir|rm|cp|mv|echo|wc|which|clear|curl|wget|unzip|tar|pip|conda"
)
# a shell word followed only by plain words and flags: `ls`, `ls -l data`, never `head = 3` or `ls(x)`
_BARE_SHELL_RE = re.compile(rf"^\s*(?:{_SHELL_WORDS})(?:\s+[\w./~*-]+)*\s*$")
_HELP_RE = re.compile(r"^\s*[\w.]+\?{1,2}\s*$")

# import name -> package, where they differ
_PACKAGES: dict[str, str] = {
    "sklearn": "scikit-learn",
    "cv2": "opencv-python",
    "PIL": "pillow",
    "bs4": "beautifulsoup4",
    "yaml": "pyyaml",
    "dateutil": "python-dateutil",
}


def is_ipython_line(line: str) -> bool:
    """A line only IPython understands: a magic (`%`, `%%`), a `!shell` line, a bare shell line or `obj?`."""
    stripped = line.lstrip()
    return (
        stripped.startswith(("%", "!"))
        or bool(_BARE_SHELL_RE.match(line))
        or bool(_HELP_RE.match(line))
    )


def extract_python(markdown: str) -> str:
    """The python fences of a notebook-style .md, joined, with IPython-only lines made no-ops.

    A stripped line becomes `pass` at its own indent, so a block that held only a magic stays valid.
    """
    cells: list[str] = []
    for match in _FENCE_RE.finditer(markdown):
        lines = []
        for line in match.group(1).strip("\n").splitlines():
            if is_ipython_line(line):
                line = line[: len(line) - len(line.lstrip())] + "pass"
            lines.append(line)
        cells.append("\n".join(lines))
    return "\n\n".join(cells) + "\n"


def packages_for(code: str, local: frozenset[str] = frozenset()) -> list[str]:
    """Third-party packages the code's imports name; stdlib names and the `local` modules are left out."""
    names: set[str] = set(re.findall(r"^\s*(?:import|from)\s+([A-Za-z_]\w*)", code, re.MULTILINE))
    third: list[str] = sorted(
        n for n in names if n not in sys.stdlib_module_names and n not in local
    )
    return [_PACKAGES.get(n, n) for n in third]


_HEADER_RE = re.compile(r"^# /// script\s*$", re.MULTILINE)


def has_script_header(code: str) -> bool:
    """Whether the file declares its own dependencies (PEP 723 inline script metadata)."""
    return bool(_HEADER_RE.search(code))


def local_modules(folder: Path) -> frozenset[str]:
    """Module names a lab can import from disk: this folder's and the sibling practice folders'."""
    names = {p.stem for p in folder.glob("*.py")} | {p.name for p in folder.iterdir() if p.is_dir()}
    names |= {p.stem for p in folder.parent.parent.glob(f"*/{folder.name}/*.py")}
    return frozenset(names)


def online_labs(folder: Path) -> set[str]:
    """`.py` files the manifest marks `runs_offline: false`: they need the network or a key to run."""
    try:
        data = yaml.safe_load((folder / "manifest.yaml").read_text())
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return set()
    out: set[str] = set()
    for entry in (data.get("examples") if isinstance(data, dict) else None) or []:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            continue
        parts = Path(entry["path"]).parts
        is_lab = len(parts) == 2 and parts[0] == folder.name and parts[1].endswith(".py")
        if is_lab and entry.get("runs_offline") is False:
            out.add(parts[1])
    return out


def missing_needs(folder: Path) -> dict[str, list[str]]:
    """Labs whose manifest `needs` names a path that is not there: {lab: [missing paths]}.

    `needs` lists files a lab reads but does not make, relative to the practice folder: a dataset
    that is fetched and not tracked, or the output of an earlier lab.
    """
    try:
        data = yaml.safe_load((folder / "manifest.yaml").read_text())
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return {}
    out: dict[str, list[str]] = {}
    for entry in (data.get("examples") if isinstance(data, dict) else None) or []:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            continue
        parts = Path(entry["path"]).parts
        needs = entry.get("needs")
        if len(parts) != 2 or parts[0] != folder.name or not isinstance(needs, list):
            continue
        missing = [n for n in needs if isinstance(n, str) and not (folder / n).exists()]
        if missing:
            out[parts[1]] = missing
    return out


def scratch_copy(folder: Path, tmp: Path) -> Path:
    """Copy `folder` to `<tmp>/course/<module>/<practice>` and link its neighbours beside it.

    The module's other entries and the course's other modules become symlinks, so relative paths out
    of the practice folder resolve as they do in the tree. Only the practice folder itself is a copy.
    """
    module = tmp / "course" / folder.parent.name
    work = module / folder.name
    shutil.copytree(folder, work, ignore=shutil.ignore_patterns("__pycache__"))
    for real, scratch in ((folder.parent, module), (folder.parent.parent, module.parent)):
        if real == real.parent:  # the filesystem root has no neighbours worth linking
            continue
        for entry in real.iterdir():
            link = scratch / entry.name
            if not link.exists() and not link.is_symlink():
                link.symlink_to(entry, target_is_directory=entry.is_dir())
    return work


def notebook_labs(folder: Path) -> dict[str, bool]:
    """File name -> `runs_offline` for the manifest's `language: jupyter` entries that are `.md` files.

    Directory entries are left out. A missing `runs_offline` counts as true.
    """
    try:
        data = yaml.safe_load((folder / "manifest.yaml").read_text())
    except (OSError, UnicodeDecodeError, yaml.YAMLError):
        return {}
    out: dict[str, bool] = {}
    for entry in (data.get("examples") if isinstance(data, dict) else None) or []:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            continue
        parts = Path(entry["path"]).parts
        if entry.get("language") != "jupyter" or len(parts) != 2 or parts[0] != folder.name:
            continue
        if parts[1].endswith(".md") and (folder / parts[1]).is_file():
            out[parts[1]] = entry.get("runs_offline") is not False
    return out


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="librarian courses check smoke-labs", description=(__doc__ or "").splitlines()[0]
    )
    ap.add_argument(
        "folder", help="a practice folder, e.g. data-analytics/06-applied-analyses/practice"
    )
    ap.add_argument(
        "--pattern", help="run only labs whose file name matches (default: every *.py and notebook)"
    )
    ap.add_argument("--timeout", type=float, default=600, help="seconds allowed for each lab")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument(
        "--offline", action="store_true", help="use only packages already in uv's cache"
    )
    ap.add_argument(
        "--include-online",
        action="store_true",
        help="also run notebooks whose manifest says runs_offline: false",
    )
    args = ap.parse_args(argv)

    folder = find_folder(args.folder, default_root(), get_settings().course_sources_dir)
    if folder is None:
        print(f"no such practice folder: {args.folder}")
        return 2
    skipped = helpers(folder)
    labs = sorted(p.name for p in folder.glob("*.py") if p.name not in skipped)
    notebooks = notebook_labs(folder)
    if args.pattern:
        labs = [n for n in labs if fnmatch.fnmatch(n, args.pattern)]
        notebooks = {n: v for n, v in notebooks.items() if fnmatch.fnmatch(n, args.pattern)}
    if not labs and not notebooks:
        print(f"no labs match {args.pattern or '*'} in {args.folder}")
        return 2
    offline_flag = ["--offline"] if args.offline else []
    online = set() if args.include_online else online_labs(folder)
    unmet = missing_needs(folder)
    local = local_modules(folder)
    with tempfile.TemporaryDirectory() as tmp:
        work = scratch_copy(folder, Path(tmp))
        with ThreadPoolExecutor(args.jobs) as pool:
            futures = []
            skipped_nb: list[Result] = []
            for lab in labs:
                if lab in online:
                    skipped_nb.append(Result(lab, "skipped", 0.0, "runs_offline: false"))
                    continue
                if lab in unmet:
                    why = "needs " + ", ".join(unmet[lab]) + " (not in this checkout)"
                    skipped_nb.append(Result(lab, "skipped", 0.0, why))
                    continue
                code = (folder / lab).read_text(encoding="utf-8", errors="replace")
                if has_script_header(code):
                    cmd = ["uv", "run", *offline_flag, "--script", lab]
                else:
                    # No header of its own: give it what its imports name, as for a notebook.
                    cmd = ["uv", "run", "--no-project", *offline_flag]
                    for pkg in packages_for(code, local):
                        cmd += ["--with", pkg]
                    cmd += ["python", lab]
                futures.append(pool.submit(run_lab, lab, cmd, work, args.timeout))
            scratch = Path(tmp) / "notebooks"
            scratch.mkdir()
            for name, offline in sorted(notebooks.items()):
                if not offline and not args.include_online:
                    skipped_nb.append(Result(name, "skipped", 0.0, "runs_offline: false"))
                    continue
                code = extract_python((folder / name).read_text(encoding="utf-8"))
                script = scratch / f"{Path(name).stem.replace('-', '_')}.py"
                script.write_text(code, encoding="utf-8")
                cmd = ["uv", "run", "--no-project", *offline_flag]
                for pkg in packages_for(code, local):
                    cmd += ["--with", pkg]
                futures.append(
                    pool.submit(run_lab, name, [*cmd, "python", str(script)], work, args.timeout)
                )
            results = [f.result() for f in futures] + skipped_nb

    for r in results:
        print(f"{r.status:8} {r.seconds:7.1f}s  {r.lab}")
        if r.tail:
            print("\n".join("    " + line for line in r.tail.splitlines()))
    skipped_n = sum(r.status == "skipped" for r in results)
    ran = [r for r in results if r.status != "skipped"]
    failed = [r for r in ran if r.status != "ok"]
    note = f", {skipped_n} skipped" if skipped_n else ""
    print(
        f"{len(ran) - len(failed)} of {len(ran)} labs passed{note}, limit {args.timeout:.0f}s each"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
