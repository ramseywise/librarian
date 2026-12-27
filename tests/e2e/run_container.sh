#!/usr/bin/env bash
# End-to-end tests against the built image, used by `make e2e-container` and CI.
#
#   IMAGE          image to run (default librarian:e2e; built from Dockerfile unless SKIP_BUILD=1)
#   E2E_PORT       host port (default 8010, so a dev API on :8000 is left alone)
#   E2E_INDEX_DIR  host directory for the search index (default var/e2e-index). It outlives the run,
#                  so the next one embeds only the pages that changed. Delete it to start over.
#   READY_TIMEOUT  seconds to wait for /readyz (default 300; the index is already built by then)
#   WARM_TIMEOUT   seconds to wait for both workers' course warm-up after that (default 900)
#   KEEP=1         leave the container running afterwards
#
# Mirrors docker-compose.yml: ./data read-only, tmpfs masks over both private dirs, a fresh
# state volume, the token from the environment, and the index built by a one-off container before the
# API starts. Built inside the API it shared the CPU with two workers' start-up, and on a CI runner
# it outgrew the readiness wait as the corpus grew.
set -euo pipefail

cd "$(dirname "$0")/../.."
IMAGE="${IMAGE:-librarian:e2e}"
PORT="${E2E_PORT:-8010}"
NAME="librarian-e2e"
VOLUME="librarian-e2e-var"
TIMEOUT="${READY_TIMEOUT:-300}"
WARM_TIMEOUT="${WARM_TIMEOUT:-900}"
WORKERS=2
INDEX_DIR="${E2E_INDEX_DIR:-$PWD/var/e2e-index}"
export E2E_TOKEN="${E2E_TOKEN:-e2e-$(od -An -N8 -tx1 /dev/urandom | tr -d ' \n')}"
export E2E_API_URL="http://localhost:${PORT}"
export E2E_UI_URL="${E2E_API_URL}"

cleanup() {
    status=$?
    if [ "${status}" -ne 0 ]; then
        # Say why it is not ready: the probe body names the failing check, and the probe's own
        # request lines are dropped so they cannot push the index build's events out of the tail.
        echo "--- /readyz"
        curl -sS "${E2E_API_URL}/readyz" 2>&1 || true
        echo
        echo "--- container logs (tail, probe requests omitted)"
        docker logs "${NAME}" 2>&1 | grep -v '"path": "/readyz"' | tail -n 80 || true
    fi
    if [ "${KEEP:-0}" != "1" ]; then
        docker rm -f "${NAME}" >/dev/null 2>&1 || true
        docker volume rm "${VOLUME}" >/dev/null 2>&1 || true
    fi
    exit "${status}"
}
trap cleanup EXIT

if [ "${SKIP_BUILD:-0}" != "1" ]; then
    docker build -f Dockerfile -t "${IMAGE}" .
fi

docker rm -f "${NAME}" >/dev/null 2>&1 || true
docker volume rm "${VOLUME}" >/dev/null 2>&1 || true
# Docker cannot create a tmpfs mountpoint inside a read-only bind mount, so the two private
# directories must exist on the host. On a clean clone they do not (both are gitignored and empty
# here), and `docker compose up` fails the same way: see the PR notes.
mkdir -p data/wiki/private data/courses/private
mkdir -p "${INDEX_DIR}"
# The image runs as uid 1000, which need not own a directory made here or restored from a CI cache.
chmod -R a+rwX "${INDEX_DIR}" 2>/dev/null || true
mounts=(
    -v "$PWD/data:/app/data:ro"
    -v "${VOLUME}:/app/var"
    -v "${INDEX_DIR}:/app/var/index"
    --tmpfs /app/data/wiki/private
    --tmpfs /app/data/courses/private
)

echo "building the search index in ${INDEX_DIR}"
docker run --rm --name "${NAME}" "${mounts[@]}" "${IMAGE}" \
    librarian index build --incremental --keep 1
echo "index built after ${SECONDS}s"

docker run -d --name "${NAME}" -p "${PORT}:8000" \
    -e LIBRARIAN_API_TOKEN="${E2E_TOKEN}" \
    -e LIBRARIAN_API_WORKERS="${WORKERS}" \
    -e LIBRARIAN_CHAT_ENABLED=false \
    -e LIBRARIAN_INDEX_AUTOBUILD=0 \
    "${mounts[@]}" \
    "${IMAGE}" >/dev/null

echo "waiting for /readyz on ${E2E_API_URL} (up to ${TIMEOUT}s)"
started=${SECONDS}
deadline=$((SECONDS + TIMEOUT))
until curl -fsS -o /dev/null "${E2E_API_URL}/readyz" 2>/dev/null; do
    if [ "$(docker inspect -f '{{.State.Running}}' "${NAME}")" != "true" ]; then
        echo "container exited before it was ready" >&2
        exit 1
    fi
    if [ "${SECONDS}" -ge "${deadline}" ]; then
        echo "not ready after ${TIMEOUT}s" >&2
        exit 1
    fi
    sleep 5
done
echo "ready after $((SECONDS - started))s"

# /readyz covers the index, not the course catalog, which each worker builds in the background. On a
# fresh volume that embeds every lesson, and a course request made meanwhile waits for all of it:
# about a minute on a laptop, longer on a CI runner, which is past the tests' request timeout.
started=${SECONDS}
deadline=$((SECONDS + WARM_TIMEOUT))
until [ "$(docker logs "${NAME}" 2>&1 | grep -c 'courses\.warmup\.done' || true)" -ge "${WORKERS}" ]; do
    if docker logs "${NAME}" 2>&1 | grep 'courses\.warmup\.failed' >&2; then
        echo "course warm-up failed" >&2
        exit 1
    fi
    if [ "${SECONDS}" -ge "${deadline}" ]; then
        echo "courses not warm after ${WARM_TIMEOUT}s" >&2
        exit 1
    fi
    sleep 5
done
echo "courses warm after $((SECONDS - started))s"

# The auth gate, probes and bundled UI; then two of the existing browser smoke tests.
uv run pytest tests/e2e/test_container.py \
    "tests/e2e/test_ui_smoke.py::test_graph_tab" \
    "tests/e2e/test_ui_smoke.py::test_courses_tab_and_concept_jump" \
    -m e2e -v
