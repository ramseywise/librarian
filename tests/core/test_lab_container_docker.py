"""The container lab runner against a real Docker daemon (issue #223).

`tests/core/test_labs.py` drives `ContainerRunner` against a fake `docker`, so it checks the
arguments passed. These tests check what Docker then enforces: the memory and process limits,
the time limit, removal on cancellation and after the API dies, isolation between concurrent
runs, and what a run can see of the host.

They need a reachable daemon and the image from `make lab-image` (or the one named by
LIBRARIAN_LAB_IMAGE), and are skipped without either. LIBRARIAN_REQUIRE_DOCKER_TESTS=1 turns
the skip into a failure, for a CI job whose whole point is to run them.

Each test's script is plain Python with no dependencies, so `uv run` starts it offline.
"""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import uuid
from collections.abc import Iterator
from pathlib import Path

import pytest

from librarian.courses.lab_container import ContainerRunner
from librarian.courses.lab_runner import CONCURRENT_RUNS, PROVIDER_KEYS, RunRequest
from librarian.courses.labs import Command, Lab

IMAGE = os.environ.get("LIBRARIAN_LAB_IMAGE", "librarian-lab-runner:latest")
COURSE, MODULE = "probe-course", "01-probe"
LABEL = "label=librarian.lab=1"


def _why_not() -> str | None:
    docker = shutil.which("docker")
    if docker is None:
        return "docker is not on PATH"
    try:
        up = subprocess.run([docker, "version"], capture_output=True, timeout=15, check=False)
        if up.returncode != 0:
            return "the Docker daemon is not reachable"
        has = subprocess.run(
            [docker, "image", "inspect", IMAGE], capture_output=True, timeout=15, check=False
        )
    except (OSError, subprocess.SubprocessError):
        return "docker did not answer"
    return None if has.returncode == 0 else f"no image {IMAGE}: run `make lab-image`"


_REASON = _why_not()
_REQUIRED = os.environ.get("LIBRARIAN_REQUIRE_DOCKER_TESTS") == "1"
pytestmark = [
    pytest.mark.docker,
    pytest.mark.skipif(_REASON is not None and not _REQUIRED, reason=_REASON or ""),
]


def _docker(*args: str) -> str:
    out = subprocess.run(["docker", *args], capture_output=True, text=True, timeout=60, check=True)
    return out.stdout


def _containers() -> set[str]:
    return set(_docker("ps", "-a", "--filter", LABEL, "--format", "{{.Names}}").split())


def _staged_dirs() -> set[Path]:
    return set(Path(tempfile.gettempdir()).glob("lab-*"))


@pytest.fixture(autouse=True)
def nothing_left_behind() -> Iterator[None]:
    """Every test must end with no lab container and no staged copy it did not start with."""
    containers, dirs = _containers(), _staged_dirs()
    yield
    assert _containers() <= containers, "a lab container outlived its run"
    assert _staged_dirs() <= dirs, "a staged copy of the lab outlived its run"


def _lab(courses: Path, script: str, *, runs_offline: bool = True) -> Lab:
    """A one-file lab holding `script`, written under `courses` the way the course lays it out."""
    practice = courses / COURSE / MODULE / "practice"
    practice.mkdir(parents=True, exist_ok=True)
    (practice / "probe.py").write_text(script)
    return Lab(
        id=f"{COURSE}/{MODULE}/practice/probe.py",
        course=COURSE,
        module=MODULE,
        path="practice/probe.py",
        title="Probe",
        purpose="A probe for the container runner.",
        pattern="other",
        language="python",
        runs_offline=runs_offline,
        verified_by="uv run probe.py",
        licence="course",
        notes=(),
        files=("probe.py",),
        run=Command(("uv", "run", "probe.py")),
    )


def _runner(courses: Path, **kwargs: object) -> ContainerRunner:
    kwargs.setdefault("timeout_s", 60)
    return ContainerRunner(
        image=IMAGE,
        sources_root=courses / "no-sources",
        courses_dir=courses,
        **kwargs,  # type: ignore[arg-type]
    )


async def _events(runner: ContainerRunner, request: RunRequest) -> list[dict]:
    return [e async for e in runner.run(request)]


def _stdout(events: list[dict]) -> str:
    return "".join(str(e["text"]) for e in events if e.get("stream") == "stdout")


def _done(events: list[dict]) -> dict:
    assert events and events[-1]["type"] == "done", events[-1:]
    return events[-1]


# ---- what a run can see of the host ----

PROBE = """import json, os, shutil, socket

def denied(path):
    try:
        with open(path, "w") as f:
            f.write("x")
    except OSError:
        return True
    return False

def offline():
    try:
        socket.create_connection(("1.1.1.1", 53), timeout=3).close()
    except OSError:
        return True
    return False

def capped():
    try:
        with open("/work/big.bin", "wb") as f:
            for _ in range(64):
                f.write(b"x" * (1 << 20))
    except OSError:
        return True
    return False

print(json.dumps({
    "uid": os.getuid(),
    "env": sorted(os.environ),
    "etc_denied": denied("/etc/probe"),
    "src_denied": denied("/src/probe"),
    "usr_denied": denied("/usr/local/probe"),
    "offline": offline(),
    "workspace_capped": capped(),
    "socket": os.path.exists("/var/run/docker.sock"),
    "docker_cli": shutil.which("docker"),
}))
"""


async def test_a_run_sees_no_host_secret_network_socket_or_writable_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-host-secret")
    monkeypatch.setenv("LIBRARIAN_PROBE_SECRET", "host-only")
    events = await _events(_runner(tmp_path, workspace_mb=16), RunRequest(_lab(tmp_path, PROBE)))
    assert _done(events)["exit"] == 0, events
    seen = json.loads(_stdout(events).strip().splitlines()[-1])
    assert seen["uid"] == 10001
    assert not {"ANTHROPIC_API_KEY", "LIBRARIAN_PROBE_SECRET"} & set(seen["env"])
    assert seen["etc_denied"] and seen["src_denied"] and seen["usr_denied"]
    assert seen["offline"]
    assert seen["workspace_capped"]  # 64 MB into a 16 MB workspace
    assert seen["socket"] is False and seen["docker_cli"] is None


# ---- the limits ----

EAT_MEMORY = """print("allocating", flush=True)
blocks = []
for _ in range(64):
    blocks.append(b"\\x01" * (16 << 20))  # 1 GB in all, every page written
print("survived", flush=True)
"""


async def test_a_run_past_the_memory_limit_is_killed_and_ends_cleanly(tmp_path: Path) -> None:
    events = await _events(_runner(tmp_path, memory_mb=128), RunRequest(_lab(tmp_path, EAT_MEMORY)))
    done = _done(events)
    out = _stdout(events)
    assert "allocating" in out and "survived" not in out
    assert done["exit"] != 0 and done["timedOut"] is False


FORK = """import os, signal, time
kids = []
try:
    for _ in range(1000):
        pid = os.fork()
        if pid == 0:
            time.sleep(60)
            os._exit(0)
        kids.append(pid)
    print("never refused", flush=True)
except OSError:
    print(f"refused after {len(kids)}", flush=True)
finally:
    for kid in kids:
        os.kill(kid, signal.SIGKILL)
"""


async def test_a_run_past_the_process_limit_is_refused_inside_and_ends_cleanly(
    tmp_path: Path,
) -> None:
    events = await _events(_runner(tmp_path, pids=64), RunRequest(_lab(tmp_path, FORK)))
    done = _done(events)
    out = _stdout(events)
    assert "refused after " in out and "never refused" not in out, out
    assert int(out.split("refused after ")[1].split()[0]) < 64
    assert done["exit"] == 0 and done["timedOut"] is False


SLEEP = """import time
print("started", flush=True)
time.sleep(120)
"""


async def test_a_run_past_the_time_limit_is_stopped(tmp_path: Path) -> None:
    events = await _events(_runner(tmp_path, timeout_s=3), RunRequest(_lab(tmp_path, SLEEP)))
    done = _done(events)
    assert done["timedOut"] is True and done["exit"] != 0
    assert done["seconds"] < 30


# ---- ending early ----


async def test_closing_the_stream_mid_run_removes_the_container_and_the_copy(
    tmp_path: Path,
) -> None:
    before = _containers()
    stream = _runner(tmp_path).run(RunRequest(_lab(tmp_path, SLEEP)))
    async for event in stream:
        if event.get("stream") == "stdout":
            assert _containers() - before, "the run's container should exist while it runs"
            break
    await stream.aclose()  # type: ignore[attr-defined]  # what a disconnected client causes
    # `nothing_left_behind` checks the container and the staged copy are gone.


API_PROCESS = """import asyncio, sys
from pathlib import Path
from librarian.courses import lab_container
from librarian.courses.lab_runner import RunRequest
from librarian.courses.labs import Command, Lab

lab_container.LIFETIME_MARGIN_S = {margin}
courses = Path({courses!r})
lab = Lab(
    id="{course}/{module}/practice/probe.py", course="{course}", module="{module}",
    path="practice/probe.py", title="Probe", purpose="", pattern="other", language="python",
    runs_offline=True, verified_by="uv run probe.py", licence="course", notes=(),
    files=("probe.py",), run=Command(("uv", "run", "probe.py")),
)
runner = lab_container.ContainerRunner(
    image={image!r}, timeout_s={timeout}, sources_root=courses / "no-sources", courses_dir=courses
)

async def main():
    async for event in runner.run(RunRequest(lab)):
        if event.get("stream") == "stdout":
            print("running", flush=True)

asyncio.run(main())
"""


def test_a_container_outlives_a_killed_api_only_by_its_own_lifetime(tmp_path: Path) -> None:
    """`kill -9` leaves nobody to remove the container: its own `sleep` and `--rm` must.

    The margin is shortened from 120 s to 3 s here, so this checks the mechanism, not how long
    a container lingers in production (the time limit plus LIFETIME_MARGIN_S). The staged copy
    on the host is left too; the next run sweeps it once it is older than its container could
    be, which this test brings about by ageing the directory instead of waiting.
    """
    _lab(tmp_path, SLEEP)
    timeout, margin = 5, 3
    code = API_PROCESS.format(
        margin=margin, courses=str(tmp_path), course=COURSE, module=MODULE, image=IMAGE,
        timeout=timeout,
    )  # fmt: skip
    before, dirs = _containers(), _staged_dirs()
    api = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True)
    try:
        assert api.stdout is not None
        # The child logs to stdout too: read past those lines to its marker.
        assert any(line.strip() == "running" for line in iter(api.stdout.readline, ""))
        mine = _containers() - before
        assert len(mine) == 1
        started = time.monotonic()
        api.send_signal(signal.SIGKILL)
        api.wait(timeout=10)
        assert _containers() & mine, "nothing removes the container the moment the API dies"
        while _containers() & mine:
            assert time.monotonic() - started < timeout + margin + 30, "the container lingered"
            time.sleep(0.5)
        left = _staged_dirs() - dirs
        assert len(left) == 1, "the killed process should have left its staged copy"
        for path in left:
            os.utime(path, (0, 0))
        events = asyncio.run(
            _events(_runner(tmp_path), RunRequest(_lab(tmp_path, "print('next')\n")))
        )
        assert _done(events)["exit"] == 0
        assert not _staged_dirs() - dirs, "the next run should sweep the leaked copy"
    finally:
        api.kill()
        for name in _containers() - before:
            subprocess.run(["docker", "rm", "--force", name], capture_output=True, check=False)
        for left in _staged_dirs() - dirs:
            shutil.rmtree(left, ignore_errors=True)


# ---- runs side by side ----

ISOLATED = """import os, time
token = {token!r}
for place in ("/work", "/tmp"):
    with open(f"{{place}}/marker-{{token}}", "w") as f:
        f.write(token)
time.sleep(3)
seen = sorted(n for place in ("/work", "/tmp") for n in os.listdir(place) if n.startswith("marker-"))
print("markers", ",".join(seen), flush=True)
"""


async def test_concurrent_runs_are_separate_and_one_past_the_limit_waits(tmp_path: Path) -> None:
    runner = _runner(tmp_path)
    lab = _lab(tmp_path, "print('replaced by each request')\n")
    tokens = [f"run{i}" for i in range(CONCURRENT_RUNS + 1)]

    async def one(token: str) -> tuple[float, float, str]:
        start = end = 0.0
        events: list[dict] = []
        request = RunRequest(lab, files={"probe.py": ISOLATED.format(token=token)})
        async for event in runner.run(request):
            events.append(event)
            if event["type"] == "start":
                start = time.monotonic()
            elif event["type"] == "done":
                end = time.monotonic()
        assert _done(events)["exit"] == 0, events
        return start, end, _stdout(events)

    results = await asyncio.gather(*(one(token) for token in tokens))
    for token, (_, _, out) in zip(tokens, results, strict=True):
        assert f"markers marker-{token},marker-{token}\n" in out, out  # its own two, no other's
    starts = sorted(start for start, _, _ in results)
    first_done = min(end for _, end, _ in results)
    assert starts[CONCURRENT_RUNS] >= first_done, "a run past CONCURRENT_RUNS started early"


# ---- a named network ----

SHOW_KEYS = """import os
keys = sorted(k for k in os.environ if k.endswith("_API_KEY"))
print("keys", keys, flush=True)
"""


async def test_an_online_lab_on_a_named_network_starts_and_still_gets_no_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The lab runs once a network is named, and no provider key reaches it.

    What a learner then reads when the provider refuses the call is a matter for a person to
    judge (issue #223); this only pins that the key is absent, so that is the error they get.
    """
    for key in PROVIDER_KEYS:
        monkeypatch.setenv(key, "sk-host-secret")
    network = f"librarian-lab-test-{uuid.uuid4().hex[:8]}"
    _docker("network", "create", "--internal", network)
    try:
        lab = _lab(tmp_path, SHOW_KEYS, runs_offline=False)
        events = await _events(_runner(tmp_path, network=network), RunRequest(lab))
        assert _done(events)["exit"] == 0, events
        assert "keys []" in _stdout(events)
    finally:
        subprocess.run(["docker", "network", "rm", network], capture_output=True, check=False)
