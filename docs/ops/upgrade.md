# Upgrade

```
./librarian upgrade sha-<short>          # a bare tag reuses the repository of the image now serving
./librarian upgrade ghcr.io/<owner>/librarian:sha-<short>
```

What it does, in order:

1. Runs `librarian ops upgrade <image>` in the `backup` service on the **current** image. It reuses a backup younger
   than `LIBRARIAN_BACKUP_MAX_AGE_MIN` (15) or takes one now. No backup, no upgrade (exit 3), nothing changed.
2. `docker compose pull librarian`, then `up -d --no-build` (the `indexer` job runs first, then `librarian`,
   which runs `librarian db upgrade` at start).
3. Waits up to `LIBRARIAN_READY_TIMEOUT` (300 s, the image's health start period) for `/readyz`.
4. On failure, brings the previous image back with `LIBRARIAN_DB_AHEAD_OK=1` and waits again. The backup from step 1 stays in the bucket.
   On success the tag is recorded in `.ops/image` (the two before it in `.ops/image.prev` and `.ops/image.prev2`).

Rollback and a database that is ahead: the new image may have migrated the database before it failed, so the
previous image finds a revision it does not ship. `librarian db upgrade` (run by the entrypoint) treats that as its own
state. With `LIBRARIAN_DB_AHEAD_OK=1` it logs both revisions (database and image head), skips the upgrade and the API
starts. Without the flag it exits 1 with "database is ahead of this image" and the container does not start, so a wrong
or stale image never runs on a newer schema by accident. Only the rollback step above sets the flag; do not put it in
`.env`. `librarian db check` fails in both cases (unknown revision), which is why `./librarian upgrade` refuses to start
from a database that is not at the serving image's head.

Why rollback is safe (an assumption, not a guarantee): migrations are **expand-only within a release** (CLAUDE.md). The previous image runs against the
upgraded schema because the new release only added nullable columns and tables. A drop or rename ships one release
after the code stopped using the column. There are no down-migrations.

If a release did break that rule, rolling back the image is not enough: `./librarian restore latest --replace
--identity <key>` returns the data to the pre-upgrade backup (writes since then are lost).

Content (wiki, courses) is separate: `./librarian content push`. Previous images stay on the host (nothing here prunes
them); do not prune the two named in `.ops/image.prev` and `.ops/image.prev2`.

## Not verified

- `./librarian upgrade` has never run on a host or against real Docker and a real registry. A test runs it against a
  fake `docker` and shows an image that never answers `/readyz` is replaced by the old tag; that proves the script's
  control flow. The ahead-of-image entrypoint path is tested on SQLite (`tests/ops/test_entrypoint.py`); that an old
  image's code works on a newer schema depends on each release's migrations being expand-only and is not proved here.
- The 300-second readiness wait: no cold start has been timed on a real host.
- That a backup younger than 15 minutes can be taken from the `backup` service against a real bucket. No bucket is
  configured.
- That `production` and `sha-` tags exist and are pullable (see the note in `deploy.md`).
