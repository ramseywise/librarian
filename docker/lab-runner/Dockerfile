# The image `ContainerRunner` (src/librarian/courses/lab_container.py) runs labs in.
#
#   make lab-image        # builds librarian-lab-runner:latest
#
# A run has no network, so everything `uv run` needs is here: a Python, uv, and a directory of
# wheels uv resolves a script's inline dependencies from (UV_FIND_LINKS, with the index off).
# A lab that needs a package not listed in requirements.txt fails with uv's own message; add
# the package there and rebuild. Nothing in the image is writable at run time.
FROM python:3.12-slim-bookworm

COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /usr/local/bin/uv

# libgomp: lightgbm and scikit-learn load it.
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /opt/lab/requirements.txt
RUN pip download --no-cache-dir --only-binary=:all: --dest /opt/lab/wheels \
        -r /opt/lab/requirements.txt \
    && chmod -R a+rX /opt/lab

ENV UV_OFFLINE=1 \
    UV_NO_INDEX=1 \
    UV_FIND_LINKS=/opt/lab/wheels \
    UV_PYTHON_DOWNLOADS=never \
    UV_PYTHON_PREFERENCE=only-system \
    UV_LINK_MODE=copy \
    UV_NO_PROGRESS=1

# The runner sets the user (a bare uid) and mounts /work and /tmp; these are only defaults.
USER 10001:10001
WORKDIR /work
CMD ["sleep", "60"]
