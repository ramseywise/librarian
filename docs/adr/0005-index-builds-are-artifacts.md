# 0005: An index build is an immutable artifact with a manifest

Date: 2026-12-23. Status: accepted (the artifact and the atomic switch predate this record; the manifest is new).

## Context

A build is one DuckDB file named by its corpus id, and `current` points at the build being served. A handle opens it
read-only and refuses a build made with another embedding model.

## Decision

Each build records what made it: schema version, embedding model and dimension, build time and the release of the
builder. `librarian index info` prints that with the row counts and, on request, a content digest that leaves out the
build time and builder so two builds of the same corpus compare equal. The handle reports `loaded`, `swapped`,
`load_failed` and `build_failed` to a hook, which the API counts on `/metrics` beside the age of the current build.

## Cost

None at serving time: the counts are read when asked for.
