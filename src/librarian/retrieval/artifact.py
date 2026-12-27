"""The search index as a build artifact: `librarian index build` writes one complete index file.

The indexer job writes `<id>.duckdb` (pages, sections, FTS, embeddings and the meta that says what built
it), then repoints `current` at it. The servers only ever read a built file (see `handle`).

`<id>` is a hash of what the index is made of: the schema version, the embedding model and the
content hash of every indexable page and lesson. The same corpus gives the same id, and building
it again reuses the file instead of re-embedding.

`current` is a relative symlink to the file, replaced atomically (a symlink to a temporary name,
then `os.replace` over `current`), so a reader sees the old build or the new one and never a gap.
A pointer file would need a read-then-open that a prune can slip between; the symlink resolves
in one step, and every platform we run on (macOS, Linux, the Docker volume) has them.
"""

from __future__ import annotations

import argparse
import contextlib
import fcntl
import hashlib
import json
import os
import re
import shutil
from collections.abc import Iterator
from pathlib import Path

import duckdb

from librarian.config import get_release
from librarian.log_config import get_logger
from librarian.retrieval import corpus, embeddings, index

log = get_logger(__name__)

CURRENT = "current"
# Builds kept after a successful one (the live one included), so a rollback is a repoint.
KEEP_BUILDS = 3
_BUILD_FILE_RE = re.compile(r"^[0-9a-f]{12}\.duckdb$")
# What `_build_into` writes before the rename, and DuckDB's write-ahead log beside it.
_PARTIAL_BUILD_RE = re.compile(r"\.duckdb\.\d+\.tmp(\.wal)?$")
# Meta rows that depend on when the build ran and what code ran it, not on what it contains.
_VOLATILE_META = ("built_at", "builder_release")


def corpus_id() -> str:
    """Deterministic id of the index the current corpus would produce (12 hex chars)."""
    rows = index.read_pages(sorted(corpus.wiki_pages())) + index.read_pages(
        sorted(corpus.course_pages())
    )
    h = hashlib.sha256()
    h.update(f"schema={index.SCHEMA_VERSION}\0".encode())
    model = embeddings.MODEL_NAME if embeddings.HAS_EMBEDDINGS else ""
    h.update(f"embedding_model={model}\0".encode())
    for row in sorted(rows, key=lambda r: r[0]):
        h.update(f"{row[0]}\0{row[6]}\0".encode())
    return h.hexdigest()[:12]


def resolve_current(index_dir: Path) -> Path | None:
    """The file `current` points at, or None when there is no pointer or it dangles."""
    pointer = index_dir / CURRENT
    try:
        target = pointer.resolve(strict=True)
    except OSError:
        return None
    return target if target.is_file() else None


def repoint(index_dir: Path, target: Path) -> None:
    """Atomically make `current` (in `index_dir`) a symlink to `target`, a file in that directory."""
    tmp = index_dir / f".{CURRENT}.{os.getpid()}"
    tmp.unlink(missing_ok=True)
    tmp.symlink_to(target.name)
    os.replace(tmp, index_dir / CURRENT)


def prune(index_dir: Path, keep: int = KEEP_BUILDS) -> list[Path]:
    """Delete all but the newest `keep` builds, never the one `current` names."""
    live = resolve_current(index_dir)
    builds = sorted(
        (p for p in index_dir.iterdir() if _BUILD_FILE_RE.match(p.name)),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    removed = [p for p in builds[max(keep, 1) :] if p != live]
    for p in removed:
        p.unlink(missing_ok=True)
        p.with_name(p.name + ".wal").unlink(missing_ok=True)
    return removed


def _remove_partial_builds(index_dir: Path) -> None:
    """Delete what killed builds left behind (a full-size file each). Call it holding `_build_lock`.

    Every build in the directory holds that lock, so a partial file seen under it has no writer.
    """
    for p in index_dir.iterdir():
        if _PARTIAL_BUILD_RE.search(p.name):
            log.info("index.partial_build_removed", file=p.name)
            p.unlink(missing_ok=True)


def _stamp(con: duckdb.DuckDBPyConnection, build_id: str) -> None:
    """Record what built the file, so a reader can refuse one made with another model."""
    index._write_embedding_meta(con)  # embedding_model and embedding_dim, as the index records them
    con.execute("INSERT OR REPLACE INTO meta VALUES ('corpus_id', ?)", [build_id])
    # Which code built it (`$LIBRARIAN_RELEASE`, else the git short sha). Provenance only: the
    # same corpus built by two releases is the same index, so the digest leaves this out.
    con.execute("INSERT OR REPLACE INTO meta VALUES ('builder_release', ?)", [get_release()])


def build_artifact(
    out: Path | None = None, *, base: Path | None = None, keep: int = KEEP_BUILDS
) -> Path:
    """Build the index file for the current corpus, repoint `current` at it and prune old builds.

    `out` is the file to write (default `<index dir>/<id>.duckdb`); `current` is repointed beside
    it. `base` is an earlier build to copy and refresh incrementally instead of re-embedding
    everything (the dev server's rebuild after an edit); without it the build is from scratch.
    Returns the file. An existing file for the same id is reused.
    """
    build_id = corpus_id()
    target = out or corpus.INDEX_DIR / f"{build_id}.duckdb"
    target.parent.mkdir(parents=True, exist_ok=True)
    with _build_lock(target.parent):
        _remove_partial_builds(target.parent)
        _build_into(target, build_id, base)
        repoint(target.parent, target)
        prune(target.parent, keep)
    return target


@contextlib.contextmanager
def _build_lock(index_dir: Path) -> Iterator[None]:
    """One build per index directory at a time, across processes (N API workers start together).

    The second builder waits, then finds the first one's file and reuses it.
    """
    with (index_dir / ".build.lock").open("w") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def _build_into(target: Path, build_id: str, base: Path | None) -> None:
    if target.exists():
        log.info("index_build_reused", path=str(target), build_id=build_id)
    else:
        tmp = target.with_name(f"{target.name}.{os.getpid()}.tmp")
        tmp.unlink(missing_ok=True)
        if base is not None:
            shutil.copyfile(base, tmp)
        con = duckdb.connect(str(tmp))
        try:
            index.build_index(con, force=base is None)
            _stamp(con, build_id)
        except BaseException:
            con.close()
            tmp.unlink(missing_ok=True)
            tmp.with_name(tmp.name + ".wal").unlink(missing_ok=True)
            raise
        con.close()  # checkpoints: the file is complete before it gets its name
        os.replace(tmp, target)
        log.info("index_built_artifact", path=str(target), build_id=build_id)


def rebuild_index() -> Path:
    """From-scratch build into the index directory and repoint `current` (`librarian mcp --rebuild`)."""
    return build_artifact()


def canonical_digest(path: Path) -> str:
    """Hash of an index file's contents, independent of storage layout and build time.

    DuckDB does not promise byte-identical files for identical contents, so equality of builds
    is judged on this: every table's rows in key order, minus the build timestamp.
    """
    con = duckdb.connect(str(path), read_only=True)
    try:
        h = hashlib.sha256()
        volatile = ", ".join(f"'{k}'" for k in _VOLATILE_META)
        queries = {
            "pages": "SELECT * FROM pages ORDER BY path",
            "course_pages": "SELECT * FROM course_pages ORDER BY path",
            "edges": "SELECT * FROM edges ORDER BY ALL",
            "sections": "SELECT * FROM sections ORDER BY path, ordinal",
            "course_sections": "SELECT * FROM course_sections ORDER BY path, ordinal",
            "meta": f"SELECT * FROM meta WHERE key NOT IN ({volatile}) ORDER BY key",
        }
        for name, sql in queries.items():
            h.update(name.encode())
            for row in con.execute(sql).fetchall():
                h.update(repr(row).encode())
        return h.hexdigest()
    finally:
        con.close()


_COUNTS = {
    "pages": "SELECT count(*) FROM pages",
    "pages_embedded": "SELECT count(*) FROM pages WHERE embedding IS NOT NULL",
    "lessons": "SELECT count(*) FROM course_pages",
    "lessons_embedded": "SELECT count(*) FROM course_pages WHERE embedding IS NOT NULL",
    "sections": "SELECT count(*) FROM sections",
    "course_sections": "SELECT count(*) FROM course_sections",
    "edges": "SELECT count(*) FROM edges",
}


def manifest(path: Path, *, digest: bool = False) -> dict[str, object]:
    """What an index file is and where it came from: its meta rows, row counts and size.

    Counts are read from the tables, not stamped at build, so they cannot disagree with the
    contents. A file built before a meta key existed reports None for it. `digest` adds
    `canonical_digest`, which reads every row.
    """
    con = duckdb.connect(str(path), read_only=True)
    try:
        meta = dict(con.execute("SELECT key, val FROM meta").fetchall())
        counts = {}
        for name, sql in _COUNTS.items():
            row = con.execute(sql).fetchone()
            counts[name] = row[0] if row else 0
    finally:
        con.close()
    built_at = meta.get("built_at")
    dim = meta.get("embedding_dim")
    out: dict[str, object] = {
        "file": path.name,
        "build_id": meta.get("corpus_id"),
        "schema_version": meta.get("schema_version"),
        "embedding_model": meta.get("embedding_model") or None,
        "embedding_dim": int(dim) if dim else None,
        "built_at": float(built_at) if built_at else None,
        "builder_release": meta.get("builder_release"),
        "size_bytes": path.stat().st_size,
        "counts": counts,
    }
    if digest:
        out["digest"] = canonical_digest(path)
    return out


def info_main(argv: list[str] | None = None) -> int:
    """`librarian index info [FILE] [--digest]`: the manifest of a build, as JSON."""
    ap = argparse.ArgumentParser(prog="librarian index info", description=info_main.__doc__)
    ap.add_argument("file", nargs="?", type=Path, help="an index file (default: the current build)")
    ap.add_argument("--digest", action="store_true", help="also hash the contents (reads all rows)")
    args = ap.parse_args(argv)
    path = args.file or resolve_current(corpus.INDEX_DIR)
    if path is None or not path.is_file():
        print("No index build found. Run `librarian index build`.")
        return 1
    print(json.dumps(manifest(path, digest=args.digest), indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    """`librarian index build [--out FILE] [--keep N] [--incremental]`."""
    ap = argparse.ArgumentParser(prog="librarian index build", description=__doc__)
    ap.add_argument(
        "--out", type=Path, help="file to write (default: <state dir>/index/<id>.duckdb)"
    )
    ap.add_argument("--keep", type=int, default=KEEP_BUILDS, help="builds to keep (default 3)")
    ap.add_argument(
        "--incremental",
        action="store_true",
        help="start from the build `current` names and embed only the pages that changed;"
        " from scratch when there is none, or it has another schema or embedding model",
    )
    args = ap.parse_args(argv)
    index_dir = args.out.parent if args.out else corpus.INDEX_DIR
    base = resolve_current(index_dir) if args.incremental else None
    path = build_artifact(args.out, base=base, keep=args.keep)
    print(f"{path}  current -> {path.name}  digest {canonical_digest(path)[:16]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
