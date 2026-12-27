"""Ingest manifest — tracks what's been compiled into the wiki.

Each line in raw/manifest.jsonl is one ingested file:
  {"path": "raw/web/foo.md", "hash": "sha256:...", "ingested_at": "2026-04-24", "wiki_pages": [...],
   "run_id": "20260424T101500Z-1a2b3c"}

`hash` is the content hash of the raw file as it was when compiled, `wiki_pages` the pages it
produced and `run_id` the ingest run that wrote the entry (every file marked in one
`ManifestSession` shares it). `run_id` is optional: entries written before it existed lack it and
load unchanged (it is never invented afterwards: the run that compiled them is not known, so
`provenance` prints `-`). Ten early entries spelled the date key `ingested`; `migrate_keys`
renames it and changes nothing else. Together they answer "which version of this raw file produced this page, in which
run"; `provenance()` reads that back for one page.

Use check() before ingesting to skip unchanged files.
Use mark() after ingesting to record the result.

For batch operations, use ManifestSession to avoid O(N²) _load() calls:

    with ManifestSession() as ms:
        for path in paths:
            needs, reason = ms.check(path)
            if needs:
                ms.mark(path, wiki_pages)
"""

from __future__ import annotations

import contextlib
import fcntl
import hashlib
import json
import os
import tempfile
import uuid
from collections.abc import Iterator
from datetime import UTC, date, datetime
from pathlib import Path

from librarian.config import get_settings

REPO_ROOT = get_settings().root
MANIFEST_PATH = get_settings().manifest_path


def _load() -> dict[str, dict]:
    if not MANIFEST_PATH.exists():
        return {}
    entries = {}
    for line in MANIFEST_PATH.read_text().splitlines():
        line = line.strip()
        if line:
            entry = json.loads(line)
            entries[entry["path"]] = entry
    return entries


def _save(entries: dict[str, dict]) -> None:
    """Write the manifest atomically: temp file in the same dir, fsync, then os.replace.

    A crash mid-write leaves the old manifest intact rather than a truncated one.
    """
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(e, ensure_ascii=False) for e in entries.values()]
    fd, tmp_name = tempfile.mkstemp(dir=MANIFEST_PATH.parent, prefix=".manifest.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as fh:
            fh.write("\n".join(lines) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_name, MANIFEST_PATH)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(tmp_name)
        raise


@contextlib.contextmanager
def _lock() -> Iterator[None]:
    """Hold an exclusive lock on the manifest across processes, so two ingests cannot interleave.

    A sidecar lock file, because the manifest itself is replaced on every save. Not reentrant:
    flock on a second descriptor in the same process blocks.
    """
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST_PATH.with_name(MANIFEST_PATH.name + ".lock").open("w") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)


def new_run_id() -> str:
    """A sortable id for one ingest run: UTC timestamp plus a random suffix."""
    return f"{datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:6]}"


def _withdrawal(entry: dict | None) -> dict:
    """The withdrawal fields of an entry (`librarian ingest withdraw`), kept when it is re-marked."""
    return {
        k: v
        for k, v in (entry or {}).items()
        if k in ("withdrawn_at", "withdrawn_reason", "rebuild_pending")
    }


PRIOR_KEEP = 10  # replaced entries kept per source; older ones drop off the front


def _prior(entry: dict | None) -> dict:
    """The entry being replaced, appended to its own `prior` list (expand-only; flat, oldest first).

    Keeps the newest `PRIOR_KEEP`, so a source recompiled often does not grow the manifest without
    end. Readers that do not know `prior` ignore it. Empty when there was no earlier entry.
    """
    if not entry:
        return {}
    earlier = [dict(e) for e in entry.get("prior", [])]
    kept = [*earlier, {k: v for k, v in entry.items() if k != "prior"}][-PRIOR_KEEP:]
    return {"prior": kept}


def withdrawn_sources() -> list[dict[str, str]]:
    """Public raw sources marked withdrawn, as `{path, withdrawn_at}`, sorted by path.

    A release manifest carries this list (#242) so a host can refuse to bring back a page that
    cites one. Paths under a `private/` directory are left out: a release never names them.
    """
    return [
        {"path": rel, "withdrawn_at": str(e["withdrawn_at"])}
        for rel, e in sorted(_load().items())
        if e.get("withdrawn_at") and "private" not in Path(rel).parts
    ]


def ingested_on(entry: dict) -> str:
    """The date an entry was compiled; the old key `ingested` is still read (see `migrate_keys`)."""
    return str(entry.get("ingested_at") or entry.get("ingested") or "unknown date")


def migrate_keys(*, dry_run: bool = False) -> list[str]:
    """Rename the old `ingested` key to `ingested_at`; returns the paths of the entries changed.

    Only the key is renamed, in place: hash, pages and date keep their values and their order,
    and no `run_id` is added. An entry that has both keys keeps its `ingested_at`. Idempotent.
    """
    with _lock():
        entries = _load()
        old = [rel for rel, e in entries.items() if "ingested" in e]
        if old and not dry_run:
            for rel in old:
                e = entries[rel]
                entries[rel] = {
                    ("ingested_at" if k == "ingested" else k): v
                    for k, v in e.items()
                    if not (k == "ingested" and e.get("ingested_at"))
                }
            _save(entries)
    return old


def file_hash(path: Path) -> str:
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    return f"sha256:{h[:16]}"


def check(path: str | Path) -> tuple[bool, str]:
    """Return (needs_ingest, reason). False means skip — already ingested unchanged.

    Note: calls _load() on each invocation. For batch operations prefer ManifestSession.
    """
    p = Path(path)
    rel = str(p.relative_to(REPO_ROOT)) if p.is_absolute() else str(p)
    if not p.exists():
        return False, f"file not found: {rel}"
    current_hash = file_hash(p)
    entries = _load()
    if rel in entries and entries[rel].get("withdrawn_at"):
        return False, f"withdrawn on {entries[rel]['withdrawn_at']}"
    if rel not in entries:
        return True, "not yet ingested"
    if entries[rel]["hash"] != current_hash:
        return True, f"changed since {ingested_on(entries[rel])}"
    return False, f"already ingested on {ingested_on(entries[rel])} (unchanged)"


def mark(path: str | Path, wiki_pages: list[str], run_id: str | None = None) -> None:
    """Record a completed ingest for path, under `run_id` (a fresh one when not given).

    Note: calls _load() on each invocation. For batch operations prefer ManifestSession.
    """
    p = Path(path)
    rel = str(p.relative_to(REPO_ROOT)) if p.is_absolute() else str(p)
    with _lock():
        entries = _load()
        entries[rel] = {
            "path": rel,
            "hash": file_hash(p),
            "ingested_at": date.today().isoformat(),
            "wiki_pages": wiki_pages,
            "run_id": run_id or new_run_id(),
            **_withdrawal(entries.get(rel)),
            **_prior(entries.get(rel)),
        }
        _save(entries)


class ManifestSession:
    """Context manager for batch ingest — loads manifest once, saves on exit.

    Holds the manifest lock for the whole session, so a second ingest waits for this one.

    Fixes the O(N²) _load() pattern (#36): each check()/mark() call inside the
    session operates on the in-memory dict rather than re-reading the file.

        with ManifestSession() as ms:
            for path in paths:
                needs, reason = ms.check(path)
                if needs:
                    ms.mark(path, wiki_pages)
    """

    def __init__(self) -> None:
        self._entries: dict[str, dict] = {}
        self._dirty = False
        self.run_id = new_run_id()
        self._stack = contextlib.ExitStack()

    def __enter__(self) -> ManifestSession:
        self._stack.enter_context(_lock())
        self._entries = _load()
        return self

    def __exit__(self, *_: object) -> None:
        try:
            if self._dirty:
                _save(self._entries)
        finally:
            self._stack.close()

    def check(self, path: str | Path) -> tuple[bool, str]:
        """Return (needs_ingest, reason). False means skip — already ingested unchanged."""
        p = Path(path)
        rel = str(p.relative_to(REPO_ROOT)) if p.is_absolute() else str(p)
        if not p.exists():
            return False, f"file not found: {rel}"
        current_hash = file_hash(p)
        if self._entries.get(rel, {}).get("withdrawn_at"):
            return False, f"withdrawn on {self._entries[rel]['withdrawn_at']}"
        if rel not in self._entries:
            return True, "not yet ingested"
        if self._entries[rel]["hash"] != current_hash:
            return True, f"changed since {ingested_on(self._entries[rel])}"
        return False, f"already ingested on {ingested_on(self._entries[rel])} (unchanged)"

    def mark(self, path: str | Path, wiki_pages: list[str]) -> None:
        """Record a completed ingest for path."""
        p = Path(path)
        rel = str(p.relative_to(REPO_ROOT)) if p.is_absolute() else str(p)
        self._entries[rel] = {
            "path": rel,
            "hash": file_hash(p),
            "ingested_at": date.today().isoformat(),
            "wiki_pages": wiki_pages,
            "run_id": self.run_id,
            **_withdrawal(self._entries.get(rel)),
            **_prior(self._entries.get(rel)),
        }
        self._dirty = True


def coverage_gaps(raw_dir: str | Path = "data/raw") -> list[dict]:
    """Return raw .md files with no manifest entry, grouped by directory."""
    root = REPO_ROOT / raw_dir
    entries = _load()
    gaps = []
    for f in sorted(root.rglob("*.md")):
        rel = str(f.relative_to(REPO_ROOT))
        if rel not in entries:
            gaps.append({"path": rel, "size_kb": round(f.stat().st_size / 1024, 1)})
    return gaps


def pending(patterns: list[str]) -> list[tuple[str, str]]:
    """(status, repo-relative path) for each matching file that is `new` or `changed`.

    A pattern is a file, a directory (every `.md` under it) or a glob; relative ones resolve
    against the repo root. Files the manifest holds unchanged are left out.
    """
    import glob

    entries = _load()
    seen: set[Path] = set()
    for pattern in patterns:
        p = Path(pattern)
        p = p if p.is_absolute() else REPO_ROOT / p
        if p.is_dir():
            seen.update(p.rglob("*.md"))
        elif any(c in pattern for c in "*?["):
            seen.update(Path(m) for m in glob.glob(str(p), recursive=True) if Path(m).is_file())
        elif p.is_file():
            seen.add(p)
    out = []
    for f in sorted(seen):
        rel = str(f.relative_to(REPO_ROOT)) if f.is_relative_to(REPO_ROOT) else str(f)
        entry = entries.get(rel)
        if entry is None:
            out.append(("new", rel))
        elif entry.get("withdrawn_at"):
            continue  # withdrawn: never recompiled, whatever the file says now
        elif entry["hash"] != file_hash(f):
            out.append(("changed", rel))
    return out


def provenance(page: str | Path) -> list[dict]:
    """Manifest entries (path, hash, date, run) of every raw file recorded as producing `page`.

    `page` is repo-relative (`data/wiki/rag/x.md`). Entries written before `run_id` existed
    report `run_id` as None.
    """
    want = str(page)
    return [
        {
            "path": e["path"],
            "hash": e.get("hash"),
            "ingested_at": ingested_on(e),
            "run_id": e.get("run_id"),
        }
        for e in _load().values()
        if want in e.get("wiki_pages", [])
    ]


def field_coverage() -> dict[str, int]:
    """Read-only: how many manifest entries have each provenance field (nothing is rewritten)."""
    entries = _load().values()
    return {
        "entries": len(entries),
        "hash": sum(bool(e.get("hash")) for e in entries),
        "wiki_pages": sum("wiki_pages" in e for e in entries),
        "wiki_pages_non_empty": sum(bool(e.get("wiki_pages")) for e in entries),
        "run_id": sum(bool(e.get("run_id")) for e in entries),
    }


def summary() -> dict:
    entries = _load()
    gaps = coverage_gaps()
    return {
        "ingested": len(entries),
        "pending": len(gaps),
        "total_wiki_pages_touched": sum(len(e.get("wiki_pages", [])) for e in entries.values()),
    }


def main(argv: list[str] | None = None) -> int:
    """`librarian ingest mark <files> --pages <page>...` records ingests; no args shows status."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Ingest manifest: mark compiled files, show status."
    )
    commands = parser.add_subparsers(dest="command")
    mk = commands.add_parser("mark", help="record files as compiled into the given wiki pages")
    mk.add_argument("files", nargs="+", type=Path)
    mk.add_argument("--pages", nargs="*", default=[], help="data/wiki/... paths they produced")
    commands.add_parser("status", help="counts and the first pending raw files")
    commands.add_parser("fields", help="how many entries carry hash, wiki_pages and run_id")
    pv = commands.add_parser("provenance", help="raw files and runs recorded for a wiki page")
    pv.add_argument("page", help="repo-relative page path, e.g. data/wiki/rag/x.md")
    pd = commands.add_parser("pending", help="new or changed files among the given paths or globs")
    pd.add_argument("paths", nargs="+", help="files, directories or globs (quote globs)")
    pd.add_argument("--count", action="store_true", help="print only the number")
    mg = commands.add_parser("migrate-keys", help="rename the old `ingested` key to `ingested_at`")
    mg.add_argument("--dry-run", action="store_true", help="list the entries; change nothing")
    args = parser.parse_args(argv)
    if args.command == "mark":
        missing = [str(f) for f in args.files if not f.is_file()]
        if missing:
            print(f"mark: not found: {' '.join(missing)}")
            return 2
        with ManifestSession() as ms:
            for f in args.files:
                ms.mark(f, list(args.pages))
        print(f"mark: {len(args.files)} file(s) recorded (run {ms.run_id})")
        return 0
    if args.command == "migrate-keys":
        changed = migrate_keys(dry_run=args.dry_run)
        for rel in changed:
            print(rel)
        verb = "would rename" if args.dry_run else "renamed"
        print(f"migrate-keys: {verb} `ingested` to `ingested_at` in {len(changed)} entries")
        return 0
    if args.command == "fields":
        for key, count in field_coverage().items():
            print(f"{key}\t{count}")
        return 0
    if args.command == "provenance":
        rows = provenance(args.page)
        for row in rows:
            print(f"{row['path']}\t{row['hash']}\t{row['ingested_at']}\t{row['run_id'] or '-'}")
        return 0 if rows else 1
    if args.command == "pending":
        found = pending(args.paths)
        if args.count:
            print(len(found))
        else:
            for status, rel in found:
                print(f"{status}\t{rel}")
        return 0
    s = summary()
    print(
        f"Ingested: {s['ingested']}  Pending: {s['pending']}  Wiki pages touched: {s['total_wiki_pages_touched']}"
    )
    for gap in coverage_gaps()[:20]:
        print(f"  PENDING  {gap['path']}  ({gap['size_kb']} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
