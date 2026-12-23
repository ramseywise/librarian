# 0001: Lab code can run in a container that holds no host secret

Date: 2026-12-23. Status: accepted, built, not run on a host.

## Context

A lab run executes Python that the learner can edit. The local runner starts it with `uv` as the API's own user, with
the API's environment, and passes provider keys to labs marked online.

## Decision

`LIBRARIAN_LAB_RUNNER=container` runs each lab in a fresh container from `docker/lab-runner/`: a non-root user, a
read-only root, no network unless the lab is online and a network is configured, memory, CPU and process limits, and
no variable from the host environment. The local runner stays the default, behind `LIBRARIAN_DEV_RUN_LABS` and never
in public mode.

## Cost

A lab's dependencies must be in the image (`make lab-image`). The API needs access to a Docker daemon, which is itself
a privilege; on a shared host that argues for a separate runner service. Online labs in the local runner still receive
provider keys.
