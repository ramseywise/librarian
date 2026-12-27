"""Sources that were deleted or changed after they were compiled, and the pages that cite them.

    uv run librarian ingest stale
    uv run librarian ingest stale --forget

The manifest records each raw file's hash at compile time. This compares it with the raw tree as
it is now and prints one line per source that no longer matches:

- `deleted`: the raw file is gone. Every page that still lists it in `sources:` rests on
  something that cannot be re-read. A page with another source left only needs the dead entry
  removed and its claims re-checked; a page with none left is `UNSUPPORTED` (lint blocks on it).
- `changed`: the file's hash differs from the compiled one. Its pages may state what the source
  no longer says; recompile it (it is also in `ingest pending`).

- `withdrawn`: `librarian ingest withdraw` recorded it and a page that is not a tombstone still
  cites it, or a page it listed as `rebuild_pending` has not been cleared (`ingest withdraw
  --cleared`, after `ingest-reviewer` passes the rewrite). Listed until those pages are retired,
  re-sourced and cleared (docs/source-lifecycle.md).

Public pages are named; pages under `private/` are only counted. Nothing in the wiki is written:
what to do with a page is a judgement (re-source it, rewrite it, or retire it with
`/compact-wiki`). `--forget` drops the manifest entries of deleted sources that no page cites any
more, so a handled deletion stops being reported. Exit 1 while a deleted or withdrawn source is still cited.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field
from pathlib import Path

import frontmatter
import yaml

import librarian.ingest.manifest as manifest
from librarian.config import get_settings
from librarian.ingest.closeout import _cited_by  # pyright: ignore[reportPrivateUsage]

WIKI_DIR = get_settings().wiki_dir


@dataclass
class StaleSource:
    status: str  # deleted | withdrawn | changed
    source: str
    compiled: str  # the date the manifest recorded
    pages: list[str] = field(default_factory=list)  # public pages citing it now, repo-relative
    private_pages: int = 0
    unsupported: list[str] = field(default_factory=list)  # of `pages`: no source left on disk
    rebuild_pending: list[str] = field(default_factory=list)  # rewritten pages not yet cleared


def _has_live_source(page: Path, root: Path) -> bool:
    """True when one of the page's `sources:` is a URL or a path that exists."""
    try:
        raw = frontmatter.loads(page.read_text(errors="replace")).metadata.get("sources") or []
    except (ValueError, yaml.YAMLError):  # a malformed page is lint's to report
        return True
    listed = [raw] if isinstance(raw, str) else raw if isinstance(raw, list) else []
    for entry in listed:
        text = str(entry).strip()
        if text.startswith(("http://", "https://")) or (text and (root / text).exists()):
            return True
    return False


def _retired(page: Path) -> bool:
    try:
        tags = frontmatter.loads(page.read_text(errors="replace")).metadata.get("tags") or []
    except (ValueError, yaml.YAMLError):
        return False
    return isinstance(tags, list) and "tombstone" in tags


def stale(wiki_dir: Path | None = None) -> list[StaleSource]:
    """Every manifest entry whose raw file is gone or differs from the compiled hash."""
    wiki_dir = wiki_dir or WIKI_DIR
    root = manifest.REPO_ROOT
    cited = _cited_by(wiki_dir)
    private_dir = wiki_dir / "private"
    out: list[StaleSource] = []
    for rel, entry in manifest._load().items():  # pyright: ignore[reportPrivateUsage]
        path = root / rel
        if entry.get("withdrawn_at"):
            status = "withdrawn"
        elif not path.is_file():
            status = "deleted"
        elif entry.get("hash") != manifest.file_hash(path):
            status = "changed"
        else:
            continue
        row = StaleSource(status, rel, manifest.ingested_on(entry))
        if status == "withdrawn":
            row.rebuild_pending = [
                p
                for p in entry.get("rebuild_pending") or []
                if (root / p).is_file() and not _retired(root / p)
            ]
        for page in cited.get(rel, []):
            if status == "withdrawn" and _retired(page):
                continue  # a tombstone keeps its `sources:` but serves nothing
            if page.is_relative_to(private_dir):
                row.private_pages += 1
                continue
            name = page.relative_to(root).as_posix() if page.is_relative_to(root) else str(page)
            row.pages.append(name)
            if status == "deleted" and not _has_live_source(page, root):
                row.unsupported.append(name)
        if (
            status == "withdrawn"
            and not row.pages
            and not row.private_pages
            and not row.rebuild_pending
        ):
            continue  # withdrawn and no live page cites it: handled
        out.append(row)
    order = {"deleted": 0, "withdrawn": 1, "changed": 2}
    return sorted(out, key=lambda r: (order[r.status], r.source))


def forget(wiki_dir: Path | None = None) -> list[str]:
    """Drop manifest entries of deleted sources that no page cites any more; the paths dropped."""
    done = [
        r.source
        for r in stale(wiki_dir)
        if r.status == "deleted" and not r.pages and not r.private_pages
    ]
    if done:
        with manifest._lock():  # pyright: ignore[reportPrivateUsage]
            entries = manifest._load()  # pyright: ignore[reportPrivateUsage]
            for rel in done:
                entries.pop(rel, None)
            manifest._save(entries)  # pyright: ignore[reportPrivateUsage]
    return done


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("--forget", action="store_true", help="drop entries of uncited deleted sources")
    ap.add_argument("--count", action="store_true", help="print only the totals")
    args = ap.parse_args(argv)
    if args.forget:
        for rel in forget(WIKI_DIR):
            print(f"forgot\t{rel}")
    rows = stale(WIKI_DIR)
    if not args.count:
        for r in rows:
            private = f" (+{r.private_pages} private)" if r.private_pages else ""
            print(f"{r.status}\t{r.source}\t{r.compiled}\t{', '.join(r.pages) or '-'}{private}")
            for page in r.unsupported:
                print(f"  UNSUPPORTED: {page} has no source left on disk")
            for page in r.rebuild_pending:
                print(f"  REBUILD-PENDING: {page} has no reviewer pass yet")
    deleted = [r for r in rows if r.status == "deleted"]
    withdrawn = [r for r in rows if r.status == "withdrawn"]  # only those a live page cites
    cited = [r for r in deleted if r.pages or r.private_pages]
    print(
        f"{len(deleted)} deleted source(s), {len(cited)} still cited, "
        f"{sum(len(r.unsupported) for r in rows)} unsupported public page(s); "
        f"{len(withdrawn)} withdrawn source(s) still cited; "
        f"{len(rows) - len(deleted) - len(withdrawn)} changed source(s)",
        file=sys.stderr,
    )
    return 1 if cited or withdrawn else 0


if __name__ == "__main__":
    sys.exit(main())
