"""Labs: the manifest loader, the `verified_by` parser, the note ↔ lab joins, the local runner and
the lab routes.

Everything runs against a tmp courses tree (module constants monkeypatched, caches cleared). The
runner tests put a fake `uv` on the path that runs the script with this Python, so no lab
dependencies are installed and no network is touched.
"""

from __future__ import annotations

import asyncio
import io
import json
import os
import signal
import subprocess
import sys
import tarfile
import time
from collections.abc import Iterator
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from librarian.api.routers import courses as courses_routes
from librarian.api.security import require_user
from librarian.config import get_settings
from librarian.courses import catalog as courses
from librarian.courses import importer as ic
from librarian.courses import lab_container, lab_runner, labs
from librarian.courses.lab_container import ContainerRunner, read_images
from librarian.courses.lab_runner import LabRunError, LocalRunner, RunRequest

MOD = "data-science/01-classical-ml"

MANIFEST = """examples:
  - path: practice/importance_noise.py
    purpose: Permutation importance against noise features.
    demonstrates: []
    pattern: evaluation
    language: python
    runs_offline: true
    verified_by: uv run importance_noise.py
    licence: course
    depth: core
  - path: practice/credit-default-lab
    purpose: A full pipeline.
    demonstrates: [notes/Pipelines.md]
    pattern: pipeline
    language: python
    runs_offline: false
    verified_by: cd credit-default-lab && uv run --no-project pytest_runner.py
    licence: course
    depth: advanced
  - path: practice/chartstyle.py
    purpose: Shared chart style.
    demonstrates: []
    pattern: other
    language: python
    verified_by: none
    licence: course
  - path: practice/not_mirrored.py
    purpose: Licence unrecorded, so not here.
    demonstrates: [notes/pipelines.md]
    language: python
    licence: unrecorded
  - path: practice/widget.ts
    purpose: TypeScript, listed for reading.
    demonstrates: [notes/pipelines.md]
    language: typescript
    verified_by: npx tsx widget.ts
    licence: course
"""

SCRIPT = """import sys
from pathlib import Path
print("hello from", Path(__file__).name)
print("to stderr", file=sys.stderr)
"""


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


@pytest.fixture()
def tree(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    root = tmp_path / "courses"
    pillar = root / MOD
    _write(root / "data-science" / "_course.md", "---\ntitle: Data Science\norder: 1\n---\n")
    _write(pillar / "_module.md", "---\ntitle: Classical ML\norder: 1\n---\n")
    _write(
        pillar / "notes" / "pipelines.md",
        "---\ntitle: Pipelines\nsummary: Fit transforms inside the split.\n---\n\nBuild one.\n",
    )
    _write(
        pillar / "notes" / "importance.md",
        "---\ntitle: Feature Importance\nsummary: Which features matter.\n---\n\n"
        "Run `importance_noise.py` to see noise features rank.\n",
    )
    _write(pillar / "practice" / "manifest.yaml", MANIFEST)
    _write(pillar / "practice" / "importance_noise.py", SCRIPT)
    _write(pillar / "practice" / "chartstyle.py", "STYLE = 1\n")
    _write(pillar / "practice" / "widget.ts", "export {}\n")
    _write(pillar / "practice" / "credit-default-lab" / "run.py", "print('pipeline')\n")
    _write(pillar / "practice" / "credit-default-lab" / "features.py", "X = 1\n")
    _write(pillar / "practice" / "credit-default-lab" / "config.yaml", "k: 1\n")
    _write(pillar / "practice" / "credit-default-lab" / "data" / "big.json", "{}\n")
    # A private lesson in the same module that names the file: never linked from a lab.
    _write(
        root / "private" / MOD / "notes" / "client.md",
        "---\ntitle: Client Notes\n---\n\nWe ran importance_noise.py on client data.\n",
    )

    monkeypatch.setattr(labs, "COURSES_DIR", root)
    monkeypatch.setattr(courses, "COURSES_DIR", root)
    monkeypatch.setattr(courses, "WIKI_DIR", tmp_path / "wiki")
    monkeypatch.setattr(courses, "LESSON_VEC_CACHE", tmp_path / "cache" / "lessons.npz")
    monkeypatch.setattr(courses, "_semantic_neighbours", lambda texts, ids: None)
    labs._load.cache_clear()
    courses._load.cache_clear()
    yield root
    labs._load.cache_clear()
    courses._load.cache_clear()


# ---- verified_by → Command ----


@pytest.mark.parametrize(
    ("text", "argv", "cwd"),
    [
        ("uv run lab.py", ("uv", "run", "lab.py"), "."),
        ("uv run python lab.py --rows 10", ("uv", "run", "python", "lab.py", "--rows", "10"), "."),
        (
            "uv run --no-project --with 'psycopg[binary]' lab.py",
            ("uv", "run", "--no-project", "--with", "psycopg[binary]", "lab.py"),
            ".",
        ),
        ("uv run -m pytest -q", ("uv", "run", "-m", "pytest", "-q"), "."),
        ("cd folder && uv run main.py", ("uv", "run", "main.py"), "folder"),
    ],
)
def test_parse_check_accepts_plain_uv_runs(text: str, argv: tuple[str, ...], cwd: str) -> None:
    assert labs.parse_check(text, Path("folder")) == labs.Command(argv, cwd)


@pytest.mark.parametrize(
    "text",
    [
        "",
        "none",
        "npx tsx widget.ts",
        "uv run lab.py | head",
        "uv run lab.py > out.txt",
        "uv run $HOME/lab.py",
        "uv run ../other/lab.py",
        "uv run /abs/lab.py",
        "uv run notes.txt",
        "uv run --unknown-flag lab.py",
        "uv run -m",
        "cd elsewhere && uv run lab.py",
        "cd folder && uv run a.py && uv run b.py",
        "uv run 'unterminated",
    ],
)
def test_parse_check_refuses_anything_else(text: str) -> None:
    assert labs.parse_check(text, Path("folder")) is None


# ---- manifest loader ----


def test_loader_keeps_mirrored_labs_and_skips_helpers(tree: Path) -> None:
    found = labs.all_labs()
    assert sorted(found) == [
        f"{MOD}/practice/credit-default-lab",
        f"{MOD}/practice/importance_noise.py",
        f"{MOD}/practice/widget.ts",
    ]
    noise = found[f"{MOD}/practice/importance_noise.py"]
    assert noise.title == "Importance noise"
    assert noise.files == ("importance_noise.py",)
    assert noise.run == labs.Command(("uv", "run", "importance_noise.py"))
    assert noise.check == labs.Command(("uv", "run", "importance_noise.py"))


def test_a_lab_carries_its_depth_and_an_unknown_one_is_ignored(tree: Path) -> None:
    found = labs.all_labs()
    assert found[f"{MOD}/practice/importance_noise.py"].depth == "core"
    assert found[f"{MOD}/practice/credit-default-lab"].depth == ""  # "advanced" is not a depth
    assert found[f"{MOD}/practice/widget.ts"].depth == ""
    rows = {r["id"]: r for r in courses.list_labs()}
    assert rows[f"{MOD}/practice/importance_noise.py"]["depth"] == "core"
    assert "depth" not in rows[f"{MOD}/practice/widget.ts"]


def test_folder_lab_finds_its_entry_and_editable_files(tree: Path) -> None:
    lab = labs.get(f"{MOD}/practice/credit-default-lab")
    assert lab is not None and lab.is_folder
    assert lab.run == labs.Command(("uv", "run", "run.py"), cwd="credit-default-lab")
    assert lab.check is not None and lab.check.cwd == "credit-default-lab"
    # Scripts first; the data/ folder is never offered for editing.
    assert lab.files == (
        "credit-default-lab/features.py",
        "credit-default-lab/run.py",
        "credit-default-lab/config.yaml",
    )
    assert lab.notes == (f"{MOD}/notes/Pipelines",)
    assert lab.runs_offline is False


def test_non_python_labs_are_listed_but_never_runnable(tree: Path) -> None:
    lab = labs.get(f"{MOD}/practice/widget.ts")
    assert lab is not None and lab.run is None and lab.check is None
    assert lab.verified_by == "npx tsx widget.ts"


def test_private_manifests_are_not_read(tree: Path) -> None:
    _write(tree / "private" / MOD / "practice" / "manifest.yaml", MANIFEST)
    _write(tree / "private" / MOD / "practice" / "importance_noise.py", SCRIPT)
    labs._load.cache_clear()
    assert not [i for i in labs.all_labs() if i.startswith("private/")]


def test_lab_file_only_serves_the_labs_own_files(tree: Path) -> None:
    lab = labs.get(f"{MOD}/practice/importance_noise.py")
    assert lab is not None
    assert (
        labs.lab_file(lab, "importance_noise.py") == tree / MOD / "practice" / "importance_noise.py"
    )
    assert labs.lab_file(lab, "chartstyle.py") is None
    assert labs.lab_file(lab, "../notes/pipelines.md") is None


# ---- note ↔ lab joins ----


def test_labs_join_notes_by_manifest_and_by_filename(tree: Path) -> None:
    rows = {r["id"]: r for r in courses.list_labs()}
    noise = rows[f"{MOD}/practice/importance_noise.py"]
    # `demonstrates: []`, so the note that names the file links it; the private one never does.
    assert [n["id"] for n in noise["notes"]] == [f"{MOD}/notes/importance"]
    # The manifest's `Pipelines.md` resolves to the mirror's lower-cased note.
    folder = rows[f"{MOD}/practice/credit-default-lab"]
    assert [n["id"] for n in folder["notes"]] == [f"{MOD}/notes/pipelines"]
    assert folder["hasRun"] and folder["hasCheck"] and not folder["runsOffline"]
    assert [r["id"] for r in courses.list_labs(language="typescript")] == [
        f"{MOD}/practice/widget.ts"
    ]
    assert courses.list_labs(course="nope") == []


def test_lesson_lists_its_labs(tree: Path) -> None:
    lesson = courses.lesson_detail(f"{MOD}/notes/pipelines")
    assert lesson is not None
    assert {lab["id"] for lab in lesson["labs"]} == {
        f"{MOD}/practice/credit-default-lab",
        f"{MOD}/practice/widget.ts",
    }


def test_lab_detail_carries_files_and_commands(tree: Path) -> None:
    detail = courses.lab_detail(f"{MOD}/practice/credit-default-lab")
    assert detail is not None
    assert [f["path"] for f in detail["files"]][:2] == [
        "credit-default-lab/features.py",
        "credit-default-lab/run.py",
    ]
    assert detail["run"] == "cd credit-default-lab && uv run run.py"
    assert detail["check"] == "cd credit-default-lab && uv run --no-project pytest_runner.py"
    assert detail["licence"] == "course"
    assert courses.lab_detail("nope") is None


def test_lab_brief_shows_the_edit_as_a_diff_and_the_output_tail(tree: Path) -> None:
    lab_id = f"{MOD}/practice/importance_noise.py"
    edited = SCRIPT.replace("hello from", "edited by me")
    brief = courses.lab_brief(lab_id, {"importance_noise.py": edited}, "x" * 20_000 + "END", 1)
    assert brief is not None
    assert "Purpose: Permutation importance against noise features." in brief
    assert "- Feature Importance: Which features matter." in brief
    assert '-print("hello from"' in brief and '+print("edited by me"' in brief
    assert brief.rstrip().endswith("END") or "END" in brief
    assert "x" * 9_000 not in brief  # the output is capped, keeping its end

    unchanged = courses.lab_brief(lab_id, {"importance_noise.py": SCRIPT})
    assert unchanged is not None and "unified diff" not in unchanged and "hello from" in unchanged
    assert courses.lab_brief("nope", {}) is None


# ---- the importer ----


def test_plan_labs_mirrors_cleared_labs_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = tmp_path / "lae"
    pillar = source / "data-science" / "01-Classical-ML"
    _write(pillar / "practice" / "manifest.yaml", MANIFEST)
    for rel in (
        "importance_noise.py",
        "not_mirrored.py",
        "credit-default-lab/run.py",
        "credit-default-lab/notes.md",
    ):
        _write(pillar / "practice" / rel, "x = 1\n")
    dest = tmp_path / "courses"
    monkeypatch.setattr(ic, "COURSES_DIR", dest)
    plan = ic.Plan()
    plan.tracked = {p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file()}

    ic.plan_labs(plan, source, ["data-science"])

    got = sorted(p.relative_to(dest).as_posix() for p in plan.copies)
    assert got == [
        "data-science/01-classical-ml/practice/credit-default-lab/run.py",
        "data-science/01-classical-ml/practice/importance_noise.py",
        "data-science/01-classical-ml/practice/manifest.yaml",
    ]


# ---- the local runner ----


@pytest.fixture()
def fake_uv(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A `uv` that drops `run` and any uv flags and runs the rest with this Python."""
    shim = tmp_path / "bin" / "uv"
    _write(
        shim,
        f'#!/bin/sh\nshift\nwhile [ "${{1#-}}" != "$1" ]; do shift; done\n'
        f'exec {sys.executable} "$@"\n',
    )
    shim.chmod(0o755)
    monkeypatch.setattr(
        lab_runner.shutil, "which", lambda name: str(shim) if name == "uv" else None
    )
    return shim


def _runner(tree: Path, tmp_path: Path, timeout_s: float = 30) -> LocalRunner:
    return LocalRunner(timeout_s=timeout_s, sources_root=tmp_path / "no-sources", courses_dir=tree)


async def _events(runner: lab_runner.LabRunner, request: RunRequest) -> list[dict]:
    return [e async for e in runner.run(request)]


def _lab(lab_id: str) -> labs.Lab:
    lab = labs.get(lab_id)
    assert lab is not None
    return lab


@pytest.mark.unit
async def test_runner_streams_output_and_exit(tree: Path, tmp_path: Path, fake_uv: Path) -> None:
    lab = _lab(f"{MOD}/practice/importance_noise.py")
    events = await _events(_runner(tree, tmp_path), RunRequest(lab))
    assert events[0] == {"type": "start", "command": "uv run importance_noise.py"}
    out = "".join(str(e["text"]) for e in events if e.get("stream") == "stdout")
    err = "".join(str(e["text"]) for e in events if e.get("stream") == "stderr")
    assert "hello from importance_noise.py" in out and "to stderr" in err
    done = events[-1]
    assert done["type"] == "done" and done["exit"] == 0 and done["timedOut"] is False


@pytest.mark.unit
async def test_runner_uses_edits_in_a_copy_and_returns_figures(
    tree: Path, tmp_path: Path, fake_uv: Path
) -> None:
    lab = _lab(f"{MOD}/practice/importance_noise.py")
    source = tree / MOD / "practice" / "importance_noise.py"
    edited = (
        "from pathlib import Path\n"
        "out = Path(__file__).resolve().parents[2] / 'sources' / 'images'\n"
        "out.mkdir(parents=True, exist_ok=True)\n"
        "(out / 'fig.png').write_bytes(b'png')\n"
        "print('edited')\n"
        "raise SystemExit(3)\n"
    )
    events = await _events(
        _runner(tree, tmp_path), RunRequest(lab, files={"importance_noise.py": edited})
    )
    assert any(e.get("text") == "edited\n" for e in events)
    images = [e for e in events if e["type"] == "image"]
    assert [(i["path"], i["mime"], i["data"]) for i in images] == [
        ("sources/images/fig.png", "image/png", "cG5n")
    ]
    assert events[-1]["exit"] == 3
    assert source.read_text() == SCRIPT
    assert not (tree / "data-science" / "sources").exists()


@pytest.mark.unit
async def test_runner_kills_on_timeout(tree: Path, tmp_path: Path, fake_uv: Path) -> None:
    lab = _lab(f"{MOD}/practice/importance_noise.py")
    slow = "import time\nprint('start', flush=True)\ntime.sleep(30)\n"
    events = await _events(
        _runner(tree, tmp_path, timeout_s=1), RunRequest(lab, files={"importance_noise.py": slow})
    )
    done = events[-1]
    assert done["timedOut"] is True and done["exit"] != 0 and done["seconds"] < 10


@pytest.mark.unit
async def test_runner_env_holds_no_provider_key_unless_forwarding_is_on(
    tree: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for key in lab_runner.PROVIDER_KEYS:
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
    monkeypatch.setenv("LIBRARIAN_SECRET", "nope")
    monkeypatch.delenv("LIBRARIAN_LAB_FORWARD_KEYS", raising=False)
    get_settings.cache_clear()
    online_lab = _lab(f"{MOD}/practice/credit-default-lab")
    offline_lab = _lab(f"{MOD}/practice/importance_noise.py")
    assert "ANTHROPIC_API_KEY" not in lab_runner._env(online_lab, Path("/t"))  # the default
    assert lab_runner._withheld_keys(online_lab) == ["ANTHROPIC_API_KEY"]
    assert lab_runner._withheld_keys(offline_lab) == []

    monkeypatch.setenv("LIBRARIAN_LAB_FORWARD_KEYS", "1")
    get_settings.cache_clear()
    offline = lab_runner._env(offline_lab, Path("/t"))
    online = lab_runner._env(online_lab, Path("/t"))
    get_settings.cache_clear()
    assert "ANTHROPIC_API_KEY" not in offline and online["ANTHROPIC_API_KEY"] == "sk-test"
    assert lab_runner._withheld_keys(online_lab) == []
    assert "LIBRARIAN_SECRET" not in offline and "LIBRARIAN_SECRET" not in online
    assert offline["MPLBACKEND"] == "Agg" and offline["TMPDIR"] == "/t"


def test_validate_refuses_missing_commands_and_stray_files(tree: Path) -> None:
    with pytest.raises(LabRunError, match="no run command"):
        lab_runner.validate(RunRequest(_lab(f"{MOD}/practice/widget.ts")))
    with pytest.raises(LabRunError, match=r"chartstyle\.py"):
        lab_runner.validate(
            RunRequest(_lab(f"{MOD}/practice/importance_noise.py"), files={"chartstyle.py": ""})
        )


# ---- routes ----


@pytest.fixture()
def client(tree: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    app = FastAPI()
    app.include_router(courses_routes.router)
    app.dependency_overrides[require_user] = lambda: SimpleNamespace(id="lab-user")
    # These tests are about the runner, not the per-user limit (tests/api/test_route_limits.py).
    monkeypatch.setenv("LIBRARIAN_UMAP_RATE_LIMIT", "0")
    get_settings.cache_clear()
    with TestClient(app) as c:
        yield c


def test_lab_list_and_detail_routes(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(lab_runner, "runs_enabled", lambda: False)
    body = client.get("/api/courses/labs").json()
    assert body["canRun"] is False and len(body["labs"]) == 3
    detail = client.get(f"/api/courses/labs/{MOD}/practice/importance_noise.py").json()
    assert detail["files"][0]["text"] == SCRIPT and detail["canRun"] is False
    assert client.get("/api/courses/labs/nope").status_code == 404


def test_run_route_is_404_unless_enabled(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(lab_runner, "runs_enabled", lambda: False)
    resp = client.post("/api/courses/lab-runs", json={"lab": f"{MOD}/practice/importance_noise.py"})
    assert resp.status_code == 404


def test_run_route_streams_and_refuses_stray_files(
    client: TestClient, tree: Path, tmp_path: Path, fake_uv: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(lab_runner, "runs_enabled", lambda: True)
    monkeypatch.setattr(lab_runner, "_runner", _runner(tree, tmp_path))
    lab_id = f"{MOD}/practice/importance_noise.py"

    resp = client.post("/api/courses/lab-runs", json={"lab": lab_id, "mode": "run"})
    assert resp.status_code == 200
    events = [
        json.loads(line[len("data: ") :])
        for line in resp.text.splitlines()
        if line.startswith("data: ")
    ]
    assert events[0]["type"] == "start" and events[-1]["type"] == "done"

    stray = client.post(
        "/api/courses/lab-runs", json={"lab": lab_id, "files": {"chartstyle.py": "x"}}
    )
    assert stray.status_code == 422
    assert client.post("/api/courses/lab-runs", json={"lab": "nope"}).status_code == 404


def test_run_route_caps_file_count_and_total_request_size(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    from librarian.config import get_settings
    from librarian.courses import labs as labs_module

    monkeypatch.setattr(lab_runner, "runs_enabled", lambda: True)
    lab_id = f"{MOD}/practice/importance_noise.py"

    too_many = {f"f{i}.py": "x" for i in range(labs_module.MAX_EDITABLE_FILES + 1)}
    assert (
        client.post("/api/courses/lab-runs", json={"lab": lab_id, "files": too_many}).status_code
        == 422
    )

    monkeypatch.setenv("LIBRARIAN_LAB_RUN_MAX_TOTAL_CHARS", "1000")
    get_settings.cache_clear()
    try:
        big = {f"f{i}.py": "x" * 400 for i in range(3)}  # each file is fine, the sum is not
        resp = client.post("/api/courses/lab-runs", json={"lab": lab_id, "files": big})
        assert resp.status_code == 413
        assert resp.json()["detail"] == "request too large"
        one = {"f0.py": "x" * 400}  # under the cap: refused later, as a stray file
        assert (
            client.post("/api/courses/lab-runs", json={"lab": lab_id, "files": one}).status_code
            == 422
        )
    finally:
        monkeypatch.undo()
        get_settings.cache_clear()


# ---- the API dies mid-run ----

LONG_LAB = """import os, time
print("pid", os.getpid(), flush=True)
time.sleep(300)
"""

DYING_API = """import asyncio, sys
from pathlib import Path
from librarian.courses import labs
from librarian.courses.lab_runner import LocalRunner, RunRequest

courses = Path({courses!r})
labs.COURSES_DIR = courses
lab = labs.get({lab!r})
runner = LocalRunner(timeout_s=300, sources_root=courses / "no-sources", courses_dir=courses)

async def main():
    async for event in runner.run(RunRequest(lab)):
        if event.get("stream") == "stdout":
            print(event["text"], end="", flush=True)

asyncio.run(main())
"""


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


async def test_a_lab_dies_with_a_killed_api_and_the_next_run_sweeps_its_copy(
    tree: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`kill -9` of the process that started a lab: the guard kills the lab, a later run the copy."""
    lab_id = f"{MOD}/practice/importance_noise.py"
    (tree / lab_id).write_text(LONG_LAB)
    stage_root = tmp_path / "stage"
    stage_root.mkdir()
    api = subprocess.Popen(
        [sys.executable, "-c", DYING_API.format(courses=str(tree), lab=lab_id)],
        stdout=subprocess.PIPE,
        text=True,
        env={**os.environ, "TMPDIR": str(stage_root)},
    )
    try:
        assert api.stdout is not None
        line = next(ln for ln in iter(api.stdout.readline, "") if ln.startswith("pid "))
        lab_pid = int(line.split()[1])
        assert _alive(lab_pid)
        api.send_signal(signal.SIGKILL)
        api.wait(timeout=10)
        deadline = time.monotonic() + 10
        while _alive(lab_pid):
            assert time.monotonic() < deadline, "the lab outlived the process that started it"
            await asyncio.sleep(0.1)
    finally:
        api.kill()
    left = list(stage_root.glob("lab-run-*"))
    assert len(left) == 1, "the killed process leaves its staged copy"
    os.utime(left[0], (0, 0))  # old enough for the sweep, without waiting out the time limit
    monkeypatch.setattr(lab_runner.tempfile, "tempdir", str(stage_root))
    (tree / lab_id).write_text(SCRIPT)
    events = await _events(_runner(tree, tmp_path), RunRequest(_lab(lab_id)))
    assert events[-1]["type"] == "done" and events[-1]["exit"] == 0
    assert not list(stage_root.glob("lab-run-*"))


@pytest.mark.unit
async def test_a_lab_killed_by_a_signal_reports_that_signal(tree: Path, tmp_path: Path) -> None:
    lab_id = f"{MOD}/practice/importance_noise.py"
    (tree / lab_id).write_text("import os, signal\nos.kill(os.getpid(), signal.SIGTERM)\n")
    events = await _events(_runner(tree, tmp_path), RunRequest(_lab(lab_id)))
    assert events[-1]["type"] == "done" and events[-1]["timedOut"] is False
    assert events[-1]["exit"] != 0


# ---- the container runner ----
#
# Against a fake `docker` that records what it was asked to do. It never starts a container:
# it logs each call's arguments, prints a line for the lab's command and hands back a tar of
# figures. What a real container enforces (no network, a read-only filesystem, the limits) is
# not tested here: `tests/core/test_lab_container_docker.py` does that against real Docker.

SHIM = """#!{python}
import io, json, os, sys, tarfile, time
args = sys.argv[1:]
with open({log!r}, "a") as f:
    f.write(json.dumps({{"args": args, "env": sorted(os.environ)}}) + "\\n")
mode = open({mode!r}).read().strip() if os.path.exists({mode!r}) else ""
if args[0] == "run":
    if mode == "no-image":
        sys.stderr.write("Unable to find image\\ndocker: no such image\\n")
        sys.exit(125)
    print("container-id")
elif args[0] == "exec" and "uv" in args:
    print("ran in", next(a for a in args if a.startswith("--workdir=")), flush=True)
    sys.stderr.write("to stderr\\n")
    if mode == "slow":
        time.sleep(30)
    sys.exit(3)
elif args[0] == "exec" and "tar -cf" in args[-1]:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tar:
        for name, size in (("./data-science/sources/images/fig.png", 3), ("./data-science/x.txt", 1)):
            info = tarfile.TarInfo(name); info.size = size
            tar.addfile(info, io.BytesIO(b"png"[:size]))
    sys.stdout.buffer.write(buf.getvalue())
"""


@pytest.fixture()
def docker_log(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    log, shim = tmp_path / "docker.log", tmp_path / "bin" / "docker"
    shim.parent.mkdir(parents=True, exist_ok=True)
    shim.write_text(SHIM.format(python=sys.executable, log=str(log), mode=str(tmp_path / "mode")))
    shim.chmod(0o755)
    monkeypatch.setattr(
        lab_container.shutil, "which", lambda name: str(shim) if name == "docker" else None
    )
    return log


def _calls(log: Path) -> list[list[str]]:
    return [json.loads(line)["args"] for line in log.read_text().splitlines()]


def _container(tree: Path, tmp_path: Path, **kwargs: object) -> ContainerRunner:
    return ContainerRunner(
        image="lab:test", sources_root=tmp_path / "no-sources", courses_dir=tree, **kwargs
    )


@pytest.mark.unit
def test_the_container_is_created_with_every_restriction(tmp_path: Path) -> None:
    args = ContainerRunner(image="lab:test", timeout_s=30, memory_mb=512, pids=64).create_args(
        "lab-1", tmp_path
    )
    for flag in (
        "--rm",
        "--network=none",
        "--read-only",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        "--pull=never",
        "--user=10001:10001",
        "--memory=512m",
        "--memory-swap=512m",
        "--pids-limit=64",
        "--cpus=1.0",
        f"--volume={tmp_path}:/src:ro",
    ):
        assert flag in args
    # The only mounts: the read-only source and two sized, memory-backed scratch directories.
    mounts = [a for a in args if a.startswith(("--volume", "--tmpfs", "--mount", "-v"))]
    assert len(mounts) == 3 and sum("size=" in m for m in mounts) == 2
    assert not any(a.startswith(("--env", "-e", "--privileged")) for a in args)
    assert args[-3:] == ["lab:test", "sleep", "150"]  # outlives the run, not the afternoon


@pytest.mark.unit
async def test_a_run_streams_output_figures_and_exit_then_removes_the_container(
    tree: Path,
    tmp_path: Path,
    docker_log: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-never-forwarded")
    lab = _lab(f"{MOD}/practice/importance_noise.py")
    events = await _events(
        _container(tree, tmp_path), RunRequest(lab, files={"importance_noise.py": "print(1)\n"})
    )
    assert events[0] == {"type": "start", "command": "uv run importance_noise.py"}
    out = "".join(str(e["text"]) for e in events if e.get("stream") == "stdout")
    assert f"--workdir=/work/{MOD}/practice" in out
    assert any(e.get("stream") == "stderr" for e in events)
    images = [e for e in events if e["type"] == "image"]
    assert [(i["path"], i["mime"], i["data"]) for i in images] == [
        ("sources/images/fig.png", "image/png", "cG5n")
    ]
    assert events[-1]["type"] == "done" and events[-1]["exit"] == 3

    calls = _calls(docker_log)
    assert [c[0] for c in calls] == ["run", "exec", "exec", "exec", "rm"]
    name = next(a for a in calls[0] if a.startswith("--name=")).removeprefix("--name=")
    assert calls[-1] == ["rm", "--force", name]
    # No argument of any call carries a value from this environment, and the lab's command
    # gets only the fixed variables.
    assert "sk-never-forwarded" not in docker_log.read_text()
    passed = {a.split("=")[1] for a in calls[2] if a.startswith("--env=")}
    assert passed == set(lab_container.CONTAINER_ENV)
    # The source tree on the host holds the edit and is gone afterwards; the lab is untouched.
    staged = next(a for a in calls[0] if a.startswith("--volume=")).split(":")[0]
    assert not Path(staged.removeprefix("--volume=")).exists()
    assert (tree / MOD / "practice" / "importance_noise.py").read_text() != "print(1)\n"


@pytest.mark.unit
async def test_a_lab_that_calls_a_provider_is_refused_without_a_network(
    tree: Path,
    tmp_path: Path,
    docker_log: Path,
) -> None:
    lab = _lab(f"{MOD}/practice/credit-default-lab")
    assert lab.runs_offline is False
    events = await _events(_container(tree, tmp_path), RunRequest(lab, "check"))
    assert [e["type"] for e in events] == ["error"] and "network" in str(events[0]["message"])
    assert not docker_log.exists()

    await _events(_container(tree, tmp_path, network="egress-only"), RunRequest(lab, "check"))
    assert "--network=egress-only" in _calls(docker_log)[0]


@pytest.mark.unit
async def test_a_container_that_does_not_start_is_an_error_and_is_still_removed(
    tree: Path,
    tmp_path: Path,
    docker_log: Path,
) -> None:
    (tmp_path / "mode").write_text("no-image")
    lab = _lab(f"{MOD}/practice/importance_noise.py")
    events = await _events(_container(tree, tmp_path), RunRequest(lab))
    assert [e["type"] for e in events] == ["error"]
    assert "no such image" in str(events[0]["message"])
    assert [c[0] for c in _calls(docker_log)] == ["run", "rm"]


@pytest.mark.unit
async def test_a_run_past_the_time_limit_is_stopped_and_removed(
    tree: Path,
    tmp_path: Path,
    docker_log: Path,
) -> None:
    (tmp_path / "mode").write_text("slow")
    lab = _lab(f"{MOD}/practice/importance_noise.py")
    events = await _events(_container(tree, tmp_path, timeout_s=1), RunRequest(lab))
    done = events[-1]
    assert done["timedOut"] is True and done["exit"] != 0 and done["seconds"] < 10
    assert not [e for e in events if e["type"] == "image"]
    assert _calls(docker_log)[-1][0] == "rm"


@pytest.mark.unit
def test_the_sweep_removes_only_old_staged_copies_of_its_own_runner(tmp_path: Path) -> None:
    old, young, local = (
        tmp_path / "lab-box-old",
        tmp_path / "lab-box-young",
        tmp_path / "lab-run-old",
    )
    for path in (old, young, local):
        (path / "tree").mkdir(parents=True)
    past = time.time() - 1000
    os.utime(old, (past, past))
    os.utime(local, (past, past))  # the local runner's: not this sweep's to remove
    assert lab_runner.sweep_staged(lab_container.STAGE_PREFIX, 500, tmp_path) == 1
    assert not old.exists() and young.exists() and local.exists()
    assert lab_runner.sweep_staged(lab_container.STAGE_PREFIX, 500, tmp_path) == 0
    assert lab_runner.sweep_staged(lab_runner.STAGE_PREFIX, 500, tmp_path) == 1
    assert not local.exists() and young.exists()


@pytest.mark.unit
async def test_a_run_sweeps_a_copy_a_killed_process_left(
    tree: Path, tmp_path: Path, docker_log: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    stage_root = tmp_path / "stage"
    leaked = stage_root / "lab-box-leaked"
    leaked.mkdir(parents=True)
    os.utime(leaked, (0, 0))
    monkeypatch.setattr(lab_container.tempfile, "tempdir", str(stage_root))
    lab = _lab(f"{MOD}/practice/importance_noise.py")
    await _events(_container(tree, tmp_path), RunRequest(lab))
    assert not leaked.exists() and not list(stage_root.iterdir())


@pytest.mark.unit
async def test_without_docker_nothing_runs(
    tree: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(lab_container.shutil, "which", lambda name: None)
    lab = _lab(f"{MOD}/practice/importance_noise.py")
    events = await _events(_container(tree, tmp_path), RunRequest(lab))
    assert [e["type"] for e in events] == ["error"] and "docker" in str(events[0]["message"])


def _tar(members: list[tuple[str, bytes]]) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tar:
        for name, data in members:
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return buf.getvalue()


@pytest.mark.unit
def test_read_images_takes_only_small_images_inside_the_tree(
    tree: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    lab = _lab(f"{MOD}/practice/importance_noise.py")
    monkeypatch.setattr(lab_container, "MAX_IMAGE_BYTES", 4)
    monkeypatch.setattr(lab_container, "MAX_IMAGES", 2)
    data = _tar(
        [
            ("./data-science/a.png", b"png"),
            ("./data-science/big.png", b"too big"),
            ("./data-science/notes.txt", b"x"),
            ("./data-science/.venv/lib/logo.png", b"png"),
            ("../../etc/escape.png", b"png"),
            ("./other/b.SVG", b"svg"),
            ("./other/c.png", b"png"),
        ]
    )
    assert [(e["path"], e["mime"]) for e in read_images(data, lab)] == [
        ("a.png", "image/png"),
        ("other/b.SVG", "image/svg+xml"),
    ]
    assert read_images(b"not a tar", lab) == []
    assert read_images(data[:700], lab) == [] or len(read_images(data[:700], lab)) <= 2


@pytest.mark.unit
def test_the_setting_chooses_the_runner(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(lab_runner, "_runner", None)
    assert isinstance(lab_runner.get_runner(), lab_runner.LocalRunner)

    monkeypatch.setattr(lab_runner, "_runner", None)
    monkeypatch.setenv("LIBRARIAN_LAB_RUNNER", "container")
    monkeypatch.setenv("LIBRARIAN_LAB_IMAGE", "lab:mine")
    get_settings.cache_clear()
    try:
        runner = lab_runner.get_runner()
        assert isinstance(runner, ContainerRunner) and runner.image == "lab:mine"
        assert runner.network == "none"
    finally:
        get_settings.cache_clear()
        monkeypatch.setattr(lab_runner, "_runner", None)
