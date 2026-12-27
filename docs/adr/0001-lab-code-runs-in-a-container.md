# 0001: Lab code can run in a container that holds no host secret

Date: 2026-12-23. Status: accepted, built, run by hand on the dev Mac (2026-12-23, Docker 29.7.2; see `docs/status.md`), never on Linux or a server.

## Context

A lab run executes Python that the learner can edit. The local runner starts it with `uv` as the API's own user, with
a cleaned copy of the API's environment. Until this change it also passed provider keys to labs marked online.

## Decision

`LIBRARIAN_LAB_RUNNER=container` runs each lab in a fresh container from `docker/lab-runner/`: a non-root user, a
read-only root, no network unless the lab is online and a network is configured, memory, CPU and process limits, and
no variable from the host environment. The local runner stays the default, behind `LIBRARIAN_DEV_RUN_LABS` and never
in public mode.

## Cost

A lab's dependencies must be in the image (`make lab-image`). The API needs access to a Docker daemon, which is itself
a privilege; on a shared host that argues for a separate runner service. The local runner now withholds provider keys by default too;
`LIBRARIAN_LAB_FORWARD_KEYS=1` passes them to online labs for someone who accepts that on their own machine.
