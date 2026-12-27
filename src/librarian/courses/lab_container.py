"""The container backend for lab runs: the same `LabRunner` interface, behind `docker`.

Each run gets its own container, removed when the run ends however it ends:

- no network (`--network none`) unless LIBRARIAN_LAB_NETWORK names one;
- nothing of this process's environment: the lab sees the image's variables and the few set
  here, so no provider key, token or path of the host reaches it;
- a non-root user, every capability dropped, no privilege escalation;
- a read-only root filesystem. The only writable places are two memory-backed mounts with a
  size limit, `/work` (the copy of the lab) and `/tmp`, and they vanish with the container;
- memory, CPU and process-count limits, and the same wall-clock limit as the local runner. The
  container's own main process is a `sleep` a little longer than that limit, so a container
  outlives a crashed API by minutes, not forever.

The host's copy of the lab is mounted read-only at `/src` and copied into `/work` inside the
container, so a run cannot write to the host at all. Figures come back as a tar stream of the
image files the run wrote, read into memory under the same count and size caps as the local
runner; nothing from the container is unpacked onto the host's disk.

The image must hold `uv`, a Python, `sh`, `cp`, `find`, `sort`, `head`, `tar` and `sleep`, and
whatever lets `uv run` resolve a lab's dependencies without a network (docker/lab-runner/ builds
one with a local wheel directory). A lab that needs a package the image lacks fails with uv's
own message. Labs marked `runs_offline: false` are refused while there is no network.

A run removes its container and its staged copy when it ends. If this process is killed first
(`kill -9`, the host's memory killer), the container still exits by its own `sleep`, but nothing
is left to delete the staged copy on the host. So every run begins by sweeping staged copies old
enough that their container must be gone (`lab_runner.sweep_staged`): a leaked copy lasts until the next
run after that age, not forever.

What this is not: a second kernel. A container shares the host's kernel, so this keeps an honest
mistake or a curious learner inside the box; it is not a boundary to run hostile code behind
without a hardened runtime (gVisor, Kata, a microVM) underneath.
"""

from __future__ import annotations

import asyncio
import base64
import contextlib
import io
import shutil
import subprocess
import tarfile
import tempfile
import time
import uuid
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING

from librarian.courses.lab_runner import (
    CONCURRENT_RUNS,
    COPY_IGNORE,
    COURSES_DIR,
    IMAGE_MIME,
    MAX_IMAGE_BYTES,
    MAX_IMAGES,
    SWEEP_SLACK_S,
    Event,
    LabRunError,
    Outcome,
    RunRequest,
    stage,
    stream_output,
    sweep_staged,
    validate,
)
from librarian.log_config import get_logger

if TYPE_CHECKING:
    from librarian.config import Settings
    from librarian.courses.labs import Lab

log = get_logger(__name__)

UID = 10001  # the lab's user in the container; the image need not know it
WORK, SRC, TMP = "/work", "/src", "/tmp"
STAMP = f"{TMP}/.lab-start"
# How long the container's own `sleep` outlasts the run's time limit.
LIFETIME_MARGIN_S = 120
DOCKER_STEP_TIMEOUT_S = 60
# Staged copies on the host: their own prefix, so the sweep never touches the local runner's.
STAGE_PREFIX = "lab-box-"
# Most bytes of tar read back: the image caps, plus room for the headers.
HARVEST_MAX_BYTES = MAX_IMAGES * MAX_IMAGE_BYTES + 1_000_000
# What the lab's process sees, on top of the image's own variables.
CONTAINER_ENV = {
    "HOME": TMP,
    "TMPDIR": TMP,
    "UV_CACHE_DIR": f"{TMP}/uv-cache",
    "MPLCONFIGDIR": f"{TMP}/mpl",
    "MPLBACKEND": "Agg",
    "PYTHONUNBUFFERED": "1",
    "NO_COLOR": "1",
}


def _harvest_script() -> str:
    """List the image files written since the stamp (small ones, a bounded count) and tar them."""
    names = " -o ".join(f"-iname '*{suffix}'" for suffix in IMAGE_MIME)
    return (
        f"cd {WORK} && find . -type f -newer {STAMP} -size -{MAX_IMAGE_BYTES + 1}c "
        f"\\( {names} \\) | sort | head -n {MAX_IMAGES * 4} | tar -cf - -T -"
    )


def read_images(data: bytes, lab: Lab) -> list[Event]:
    """Image events from the harvest tar, held in memory; paths are relative to the course."""
    events: list[Event] = []
    try:
        archive = tarfile.open(fileobj=io.BytesIO(data), mode="r:")  # noqa: SIM115
    except tarfile.TarError:
        return events
    with archive:
        try:
            members = [m for m in archive if m.isfile()]
        except tarfile.TarError:
            return events
        for member in sorted(members, key=lambda m: m.name):
            path = PurePosixPath(member.name)
            parts = [p for p in path.parts if p not in (".", "/")]
            mime = IMAGE_MIME.get(path.suffix.lower())
            if mime is None or ".." in parts or set(parts) & set(COPY_IGNORE):
                continue
            if member.size > MAX_IMAGE_BYTES or len(events) >= MAX_IMAGES:
                continue
            handle = archive.extractfile(member)
            if handle is None:
                continue
            shown = parts[1:] if parts[:1] == [lab.course] else parts
            events.append(
                {
                    "type": "image",
                    "path": "/".join(shown),
                    "mime": mime,
                    "data": base64.b64encode(handle.read()).decode(),
                }
            )
    return events


def _last_line(raw: bytes) -> str:
    lines = raw.decode("utf-8", "replace").strip().splitlines()
    return lines[-1][:300] if lines else ""


@dataclass
class ContainerRunner:
    """Runs labs in disposable containers; see the module docstring for what each one is denied."""

    image: str
    timeout_s: float = 300
    network: str = "none"
    memory_mb: int = 2048
    cpus: float = 1.0
    pids: int = 256
    workspace_mb: int = 256
    tmp_mb: int = 1024
    sources_root: Path | None = None
    courses_dir: Path = COURSES_DIR
    _slots: asyncio.Semaphore = field(default_factory=lambda: asyncio.Semaphore(CONCURRENT_RUNS))

    @classmethod
    def from_settings(cls, settings: Settings) -> ContainerRunner:
        return cls(
            image=settings.lab_container_image,
            timeout_s=settings.lab_run_timeout_s,
            network=settings.lab_container_network,
            memory_mb=settings.lab_container_memory_mb,
            cpus=settings.lab_container_cpus,
            pids=settings.lab_container_pids,
            workspace_mb=settings.lab_container_workspace_mb,
            tmp_mb=settings.lab_container_tmp_mb,
        )

    def create_args(self, name: str, tree: Path) -> list[str]:
        """`docker run` arguments for one run's container (everything after `docker`)."""

        def scratch(path: str, size_mb: int) -> str:
            # `exec`: a script's environment (interpreter, extension modules) is built in /tmp.
            return f"{path}:rw,exec,nosuid,nodev,size={size_mb}m,uid={UID},gid={UID},mode=0700"

        return [
            "run",
            "--detach",
            "--rm",
            "--init",
            "--pull=never",
            f"--name={name}",
            "--label=librarian.lab=1",
            f"--network={self.network}",
            f"--user={UID}:{UID}",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            f"--memory={self.memory_mb}m",
            f"--memory-swap={self.memory_mb}m",
            f"--cpus={self.cpus}",
            f"--pids-limit={self.pids}",
            "--log-driver=none",
            f"--tmpfs={scratch(WORK, self.workspace_mb)}",
            f"--tmpfs={scratch(TMP, self.tmp_mb)}",
            f"--volume={tree}:{SRC}:ro",
            f"--workdir={WORK}",
            self.image,
            "sleep",
            str(int(self.timeout_s) + LIFETIME_MARGIN_S),
        ]

    def exec_args(self, name: str, cwd: str, argv: tuple[str, ...]) -> list[str]:
        """`docker exec` arguments for the lab's command."""
        env = [f"--env={key}={value}" for key, value in CONTAINER_ENV.items()]
        return ["exec", *env, f"--workdir={cwd}", name, *argv]

    async def run(self, request: RunRequest) -> AsyncIterator[Event]:
        validate(request)
        lab = request.lab
        command = lab.run if request.mode == "run" else lab.check
        assert command is not None  # validate
        docker = shutil.which("docker")
        if docker is None:
            yield {"type": "error", "message": "docker is not on PATH, so no lab can run here."}
            return
        if not lab.runs_offline and self.network == "none":
            yield {
                "type": "error",
                "message": "This lab calls a model provider, and labs run here without a network.",
            }
            return
        async with self._slots:
            # What a killed process left behind: older than any container it could still have.
            await asyncio.to_thread(
                sweep_staged, STAGE_PREFIX, self.timeout_s + LIFETIME_MARGIN_S + SWEEP_SLACK_S
            )
            work = Path(tempfile.mkdtemp(prefix=STAGE_PREFIX))
            name = f"librarian-lab-{uuid.uuid4().hex[:12]}"
            try:
                async for event in self._run_in(docker, name, work, request):
                    yield event
            finally:
                await asyncio.to_thread(_remove, docker, name)
                await asyncio.to_thread(shutil.rmtree, work, True)

    async def _run_in(
        self, docker: str, name: str, work: Path, request: RunRequest
    ) -> AsyncIterator[Event]:
        lab = request.lab
        command = lab.run if request.mode == "run" else lab.check
        assert command is not None
        try:
            staged = await asyncio.to_thread(
                stage, work, request, command.cwd, self.sources_root, self.courses_dir
            )
        except LabRunError as e:
            yield {"type": "error", "message": str(e)}
            return
        # The container's user is not this one: let it read the copy (and nothing else of ours).
        work.chmod(0o755)
        staged.tree.chmod(0o755)

        code, _, err = await _docker(docker, self.create_args(name, staged.tree))
        if code != 0:
            log.error("lab_container.start_failed", lab=lab.id, image=self.image, exit=code)
            yield {
                "type": "error",
                "message": f"The lab container did not start: {_last_line(err)}",
            }
            return
        copy = f"cp -R {SRC}/. {WORK}/ && touch {STAMP}"
        code, _, err = await _docker(docker, ["exec", name, "sh", "-c", copy])
        if code != 0:
            log.error("lab_container.copy_failed", lab=lab.id, exit=code)
            yield {
                "type": "error",
                "message": f"The lab did not fit the workspace: {_last_line(err)}",
            }
            return

        display = " ".join(command.argv)
        yield {
            "type": "start",
            "command": display if command.cwd == "." else f"cd {command.cwd} && {display}",
        }
        log.info(
            "lab_container.start",
            lab=lab.id,
            mode=request.mode,
            edited=len(request.files),
            network=self.network,
        )
        cwd = PurePosixPath(WORK) / staged.cwd.relative_to(staged.tree.resolve()).as_posix()
        started = time.monotonic()
        proc = await asyncio.create_subprocess_exec(
            docker,
            *self.exec_args(name, str(cwd), command.argv),
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            start_new_session=True,
        )
        outcome = Outcome()
        try:
            deadline = started + self.timeout_s
            async for event in stream_output(proc, deadline, outcome, lambda: _stop(proc)):
                yield event
        finally:
            _stop(proc)  # the client; `run` removes the container and everything in it
        seconds = round(time.monotonic() - started, 2)

        images: list[Event] = []
        if not outcome.timed_out:
            code, tar, _ = await _docker(
                docker, ["exec", name, "sh", "-c", _harvest_script()], limit=HARVEST_MAX_BYTES
            )
            if code == 0:
                images = read_images(tar, lab)
        for image in images:
            yield image
        exit_code = proc.returncode if proc.returncode is not None else -1
        log.info(
            "lab_container.done",
            lab=lab.id,
            mode=request.mode,
            exit=exit_code,
            seconds=seconds,
            timed_out=outcome.timed_out,
            images=len(images),
        )
        yield {
            "type": "done",
            "exit": exit_code,
            "seconds": seconds,
            "timedOut": outcome.timed_out,
            "truncated": outcome.truncated,
        }


def _stop(proc: asyncio.subprocess.Process) -> None:
    if proc.returncode is None:
        with contextlib.suppress(ProcessLookupError):
            proc.kill()


async def _docker(
    docker: str, args: list[str], *, limit: int = 1_000_000
) -> tuple[int, bytes, bytes]:
    """Run one short docker command: (exit code, stdout up to `limit` bytes, stderr)."""
    proc = await asyncio.create_subprocess_exec(
        docker,
        *args,
        stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    assert proc.stdout is not None and proc.stderr is not None

    async def bounded(stream: asyncio.StreamReader, most: int) -> tuple[bytes, bool]:
        chunks, size = [], 0
        while chunk := await stream.read(65536):
            size += len(chunk)
            if size > most:
                return b"".join(chunks), True
            chunks.append(chunk)
        return b"".join(chunks), False

    try:
        async with asyncio.timeout(DOCKER_STEP_TIMEOUT_S):
            (out, over), (err, _) = await asyncio.gather(
                bounded(proc.stdout, limit), bounded(proc.stderr, 65536)
            )
            if over:
                _stop(proc)
            code = await proc.wait()
    except TimeoutError:
        _stop(proc)
        return 124, b"", b"docker did not answer in time"
    finally:
        _stop(proc)
    return (1 if over else code), out, err


def _remove(docker: str, name: str) -> None:
    """Kill and remove the container; a no-op when it never started or is already gone."""
    with contextlib.suppress(OSError, subprocess.SubprocessError):
        subprocess.run(
            [docker, "rm", "--force", name],
            capture_output=True,
            timeout=DOCKER_STEP_TIMEOUT_S,
            check=False,
        )
