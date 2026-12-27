"""Everything derived from one raw source, and the record that a source is withdrawn (#234).

    uv run librarian ingest trace data/raw/web/x.md
    uv run librarian ingest trace data/raw/web/x.md --check
    uv run librarian ingest withdraw data/raw/web/x.md --reason "author asked"
    uv run librarian ingest withdraw data/raw/web/x.md --undo
    uv run librarian ingest withdraw data/raw/web/x.md --plan
    uv run librarian ingest withdraw data/raw/web/x.md --cleared data/wiki/rag/p.md

`trace` prints what rests on the source: its manifest entry, the pages citing it in `sources:`
and, per page, where the page is held (search index rows and sections, the embeddings cache, the
content release, `_index.md`) and which public lessons link it. A page's `sources:` is the only
durable link from a source to anything; every other artifact is reached through the page. Public
pages are named, pages under `private/` only counted. It reads; it writes nothing.

`withdraw` records `withdrawn_at` and `withdrawn_reason` on the manifest entry. The raw file
stays (the raw tree is append-only); from then on `ingest pending` and the ingest check skip it
and `ingest stale` reports it while a live page cites it. Nothing in the wiki is written: retiring a
sole-source page and rewriting the others is done by hand (docs/source-lifecycle.md).

`withdraw` also records `rebuild_pending` on the entry: the public pages that cite the source
next to another one. Each is rewritten from its remaining sources (`ingest-worker` rebuild
mode) and checked by `ingest-reviewer`; only then does `--cleared <page>` take it off the list,
and it refuses while the page still lists the source. The marker lives in the manifest, so no
page changes. `ingest stale` and `trace --check` stay at exit 1 while any page is pending.
`--plan` prints per citing page `retire` (sole source) or `rebuild` and writes nothing.

`trace --check` exits 1 while the source is still served: a live page cites it, or a citing
page is still in an index, the embeddings cache or the release, or a lesson links one. A store
that cannot be opened counts as not proved.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import duckdb
import frontmatter
import yaml

import librarian.ingest.manifest as manifest
from librarian.config import get_settings
from librarian.ingest.closeout import _cited_by  # pyright: ignore[reportPrivateUsage]

_WIKILINK = re.compile(r"\[\[([^\]|#]+)")

# Held outside the files this command can read. Printed with every trace so the gap is not
# mistaken for coverage.
NOT_TRACED = (
    "query cache: in memory, keyed on the index build id; dropped when a new build is served "
    "or the process restarts",
    "logs/agent.jsonl and logs/retrieval.jsonl: name cited pages; pruned by age "
    "(`librarian ops prune-logs`)",
    "earlier content releases kept on a host for rollback (`librarian release list`)",
    "git history of data/wiki/ and of any published release archive",
)


@dataclass
class Stores:
    """Where derived copies live. Defaults come from settings; tests pass a temporary tree."""

    wiki_dir: Path
    courses_dir: Path
    indexes: dict[str, Path]  # label -> duckdb file
    embeddings_cache: Path
    release_wiki: Path  # the wiki/ tree of the content release being served

    @classmethod
    def from_settings(cls) -> Stores:
        s = get_settings()
        indexes = {"index": s.index_dir / "current", "local index": s.wiki_db_path}
        for db in sorted((s.content_dir / "index").glob("*.duckdb")):
            indexes[f"release index {db.stem}"] = db
        return cls(
            s.wiki_dir, s.courses_dir, indexes, s.embeddings_cache_path, s.content_dir / "wiki"
        )


@dataclass
class PageTrace:
    page: str  # repo-relative
    tombstone: bool
    other_sources: int  # `sources:` entries besides the traced one
    held_in: list[str] = field(default_factory=list)  # stores that still hold the page
    unreadable: list[str] = field(default_factory=list)  # stores that could not be opened
    lessons: list[str] = field(default_factory=list)  # public lessons linking it


@dataclass
class Trace:
    source: str
    on_disk: bool
    state: str  # not compiled | compiled | changed | deleted | withdrawn
    entry: dict | None
    pages: list[PageTrace] = field(default_factory=list)
    private_pages: int = 0  # live pages under private/ citing it: counted, never named
    extraction: str | None = None  # the reading extraction a papers source was rendered from
    rebuild_pending: list[str] = field(default_factory=list)  # public pages not yet cleared

    def still_served(self) -> list[str]:
        """One line per place the source's content is still served from; empty when none."""
        out: list[str] = []
        for p in self.pages:
            if not p.tombstone:
                out.append(f"{p.page}: live page cites it")
            out += [f"{p.page}: held in {where}" for where in p.held_in]
            out += [f"{p.page}: could not read {where}" for where in p.unreadable]
            out += [f"{p.page}: linked from lesson {lesson}" for lesson in p.lessons]
        out += [f"{page}: rebuild pending (no reviewer pass yet)" for page in self.rebuild_pending]
        if self.private_pages:
            out.append(f"{self.private_pages} live private page(s) cite it")
        return out


def _rel(path: Path | str, root: Path) -> str:
    p = Path(path)
    if p.is_absolute():
        p = p.resolve()
        root = root.resolve()
        return p.relative_to(root).as_posix() if p.is_relative_to(root) else str(p)
    return p.as_posix()


def _meta(page: Path) -> dict:
    try:
        return dict(frontmatter.loads(page.read_text(errors="replace")).metadata)
    except (ValueError, yaml.YAMLError):  # a malformed page is lint's to report
        return {}


def _is_tombstone(meta: dict) -> bool:
    return "tombstone" in (meta.get("tags") or [])


def _source_list(meta: dict) -> list[str]:
    raw = meta.get("sources") or []
    return [
        str(x) for x in ([raw] if isinstance(raw, str) else raw if isinstance(raw, list) else [])
    ]


def state_of(entry: dict | None, path: Path) -> str:
    """The recorded state of a source. Reviewed and superseded are not recorded anywhere."""
    if entry is None:
        return "not compiled" if path.is_file() else "unknown"
    if entry.get("withdrawn_at"):
        return "withdrawn"
    if not path.is_file():
        return "deleted"
    return "compiled" if entry.get("hash") == manifest.file_hash(path) else "changed"


def live_citing(source: str, wiki_dir: Path) -> tuple[list[Path], int]:
    """Public and private-count of pages that cite `source` and are not tombstones."""
    private_dir = wiki_dir / "private"
    public: list[Path] = []
    private = 0
    for page in _cited_by(wiki_dir).get(source, []):
        if _is_tombstone(_meta(page)):
            continue
        if page.is_relative_to(private_dir):
            private += 1
        else:
            public.append(page)
    return public, private


def _held_in_db(db: Path, table: str, page: Path, wiki_rel: str) -> bool | None:
    """True when `table` has a row for the page; None when the file cannot be read.

    Rows are keyed on the absolute page path. A release index was built under another root, so
    the path is also matched on its tail below `wiki/`.
    """
    try:
        con = duckdb.connect(str(db), read_only=True)
    except duckdb.Error:
        return None
    try:
        row = con.execute(
            f"SELECT count(*) FROM {table} WHERE path = ? OR path LIKE ?",
            [str(page), f"%/wiki/{wiki_rel}"],
        ).fetchone()
        return bool(row and row[0])
    except duckdb.Error:
        return None
    finally:
        con.close()


def _lesson_links(courses_dir: Path) -> dict[str, list[str]]:
    """Link target (page stem or title, lower-cased) -> public lessons that link it."""
    out: dict[str, list[str]] = {}
    if not courses_dir.is_dir():
        return out
    private = courses_dir / "private"
    for md in sorted(courses_dir.rglob("*.md")):
        if md.is_relative_to(private):
            continue
        text = md.read_text(errors="replace")
        targets = {m.strip().lower() for m in _WIKILINK.findall(text)}
        if text.startswith("---") and "\nwiki:" in text[:4000]:
            wiki = _meta(md).get("wiki") or []
            targets |= {str(w).strip().lower() for w in ([wiki] if isinstance(wiki, str) else wiki)}
        name = md.relative_to(courses_dir).as_posix()
        for target in targets:
            out.setdefault(target, []).append(name)
    return out


def _extraction(path: Path, root: Path) -> str | None:
    """`scripts/papers/extractions/<key>.json` for a raw file rendered from a reading extraction."""
    if not path.is_file():
        return None
    try:
        key = frontmatter.loads(path.read_text(errors="replace")).metadata.get("key")
    except (ValueError, yaml.YAMLError):
        return None
    if not key:
        return None
    found = root / "scripts" / "papers" / "extractions" / f"{key}.json"
    return _rel(found, root) if found.is_file() else None


def trace(source: str | Path, stores: Stores | None = None) -> Trace:
    """Everything derived from `source` (repo-relative or absolute) as it stands now."""
    stores = stores or Stores.from_settings()
    root = manifest.REPO_ROOT
    rel = _rel(source, root)
    path = root / rel
    entry = manifest._load().get(rel)  # pyright: ignore[reportPrivateUsage]
    out = Trace(
        rel, path.is_file(), state_of(entry, path), entry, extraction=_extraction(path, root)
    )
    out.rebuild_pending = pending_pages(entry, root)
    private_dir = stores.wiki_dir / "private"
    lessons: dict[str, list[str]] | None = None
    toc = stores.wiki_dir / "_index.md"
    toc_text = toc.read_text(errors="replace") if toc.is_file() else ""
    for page in _cited_by(stores.wiki_dir).get(rel, []):
        meta = _meta(page)
        if page.is_relative_to(private_dir):
            out.private_pages += not _is_tombstone(meta)
            continue
        wiki_rel = page.relative_to(stores.wiki_dir).as_posix()
        row = PageTrace(
            _rel(page, root),
            _is_tombstone(meta),
            sum(1 for s in _source_list(meta) if s != rel),
        )
        for label, db in stores.indexes.items():
            if not db.exists():
                continue
            for table in ("pages", "sections"):
                held = _held_in_db(db, table, page, wiki_rel)
                if held is None:
                    row.unreadable.append(f"{label} ({table})")
                elif held:
                    row.held_in.append(f"{label} ({table})")
        if stores.embeddings_cache.exists():
            held = _held_in_db(stores.embeddings_cache, "embeddings", page, wiki_rel)
            if held is None:
                row.unreadable.append("embeddings cache")
            elif held:
                row.held_in.append("embeddings cache")
        shipped = stores.release_wiki / wiki_rel
        if shipped.is_file() and not _is_tombstone(_meta(shipped)):
            row.held_in.append("content release")
        title = str(meta.get("title") or "")
        if not row.tombstone and title and f"[[{title}]]" in toc_text:
            row.held_in.append("_index.md")
        if lessons is None:
            lessons = _lesson_links(stores.courses_dir)
        names = {page.stem.lower(), title.strip().lower()} - {""}
        row.lessons = sorted({lesson for n in names for lesson in lessons.get(n, [])})
        out.pages.append(row)
    return out


@dataclass(frozen=True)
class PlanRow:
    page: str  # repo-relative, public
    action: str  # retire (the source is its only one) | rebuild (rewrite from the others)


def plan(source: str | Path, wiki_dir: Path | None = None) -> list[PlanRow]:
    """What each live public page citing `source` needs if it is withdrawn."""
    wiki_dir = wiki_dir or get_settings().wiki_dir
    root = manifest.REPO_ROOT
    rel = _rel(source, root)
    rows = []
    for page in live_citing(rel, wiki_dir)[0]:
        others = [s for s in _source_list(_meta(page)) if s != rel]
        rows.append(PlanRow(_rel(page, root), "rebuild" if others else "retire"))
    return sorted(rows, key=lambda r: r.page)


def pending_pages(entry: dict | None, root: Path) -> list[str]:
    """Pages of `rebuild_pending` still to clear: on disk and not retired since."""
    out = []
    for rel in (entry or {}).get("rebuild_pending") or []:
        page = root / rel
        if page.is_file() and not _is_tombstone(_meta(page)):
            out.append(rel)
    return out


def clear_rebuilt(
    source: str | Path, pages: list[str | Path], wiki_dir: Path | None = None
) -> tuple[list[str], list[str]]:
    """Take pages off `rebuild_pending` once reviewed. Returns (cleared, refused with why).

    The reviewer's pass is a step of the procedure, not something this can see; what it checks
    is that the page no longer lists the source.
    """
    root = manifest.REPO_ROOT
    rel = _rel(source, root)
    cleared: list[str] = []
    refused: list[str] = []
    with manifest._lock():  # pyright: ignore[reportPrivateUsage]
        entries = manifest._load()  # pyright: ignore[reportPrivateUsage]
        entry = entries.get(rel)
        pending = list((entry or {}).get("rebuild_pending") or [])
        for page in pages:
            prel = _rel(page, root)
            if prel not in pending:
                refused.append(f"{prel}: not pending for {rel}")
            elif (root / prel).is_file() and rel in _source_list(_meta(root / prel)):
                refused.append(f"{prel}: still lists {rel} in sources")
            else:
                pending.remove(prel)
                cleared.append(prel)
        if entry is not None and cleared:
            if pending:
                entry["rebuild_pending"] = pending
            else:
                entry.pop("rebuild_pending", None)
            manifest._save(entries)  # pyright: ignore[reportPrivateUsage]
    return cleared, refused


def withdraw(
    source: str | Path, reason: str, *, undo: bool = False, wiki_dir: Path | None = None
) -> dict:
    """Record (or with `undo`, clear) the withdrawal of `source` on its manifest entry.

    Withdrawing also lists, as `rebuild_pending`, the public pages that cite it beside another one.
    """
    root = manifest.REPO_ROOT
    rel = _rel(source, root)
    path = root / rel
    rebuild = [r.page for r in plan(rel, wiki_dir) if r.action == "rebuild"]
    with manifest._lock():  # pyright: ignore[reportPrivateUsage]
        entries = manifest._load()  # pyright: ignore[reportPrivateUsage]
        entry = entries.get(rel)
        if entry is None:
            if not path.is_file():
                raise FileNotFoundError(rel)
            # Never compiled: recorded so that it is never ingested.
            entry = {"path": rel, "hash": manifest.file_hash(path), "wiki_pages": []}
        if undo:
            entry.pop("withdrawn_at", None)
            entry.pop("withdrawn_reason", None)
            entry.pop("rebuild_pending", None)
        else:
            entry["withdrawn_at"] = date.today().isoformat()
            entry["withdrawn_reason"] = reason
            if rebuild:
                entry["rebuild_pending"] = rebuild
        entries[rel] = entry
        manifest._save(entries)  # pyright: ignore[reportPrivateUsage]
    return entry


def _print(t: Trace) -> None:
    e = t.entry or {}
    print(f"source\t{t.source}\t{t.state}\t{'on disk' if t.on_disk else 'not on disk'}")
    if t.entry is None:
        print("manifest\tno entry")
    else:
        run = e.get("run_id") or "-"
        print(f"manifest\tcompiled {manifest.ingested_on(e)}\trun {run}\thash {e.get('hash')}")
        for old in e.get("prior", []):
            pages = ", ".join(old.get("wiki_pages", [])) or "-"
            print(
                f"prior\t{old.get('hash')}\tcompiled {manifest.ingested_on(old)}"
                f"\trun {old.get('run_id') or '-'}\tpages {pages}"
            )
        if e.get("withdrawn_at"):
            print(f"withdrawn\t{e['withdrawn_at']}\t{e.get('withdrawn_reason') or '-'}")
        for page in t.rebuild_pending:
            print(f"rebuild-pending\t{page}")
        cited = {p.page for p in t.pages}
        public_recorded = [p for p in e.get("wiki_pages", []) if "/private/" not in p]
        for page in sorted(set(public_recorded) - cited):
            print(f"recorded-only\t{page}\tin the manifest, but the page no longer cites it")
    if t.extraction:
        print(f"extraction\t{t.extraction}")
    for p in t.pages:
        kind = "tombstone" if p.tombstone else "live"
        sole = "only source" if not p.other_sources else f"{p.other_sources} other source(s)"
        print(f"page\t{p.page}\t{kind}\t{sole}")
        for where in p.held_in:
            print(f"  held\t{where}")
        for where in p.unreadable:
            print(f"  unreadable\t{where}")
        for lesson in p.lessons:
            print(f"  lesson\t{lesson}")
    if t.private_pages:
        print(f"private\t{t.private_pages} live page(s), not named")
    for line in NOT_TRACED:
        print(f"not traced\t{line}")


def trace_main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="everything derived from one raw source")
    ap.add_argument("source", help="repo-relative raw path, e.g. data/raw/web/x.md")
    ap.add_argument("--check", action="store_true", help="exit 1 while it is still served")
    args = ap.parse_args(argv)
    t = trace(args.source)
    _print(t)
    if t.entry is None and not t.on_disk and not t.pages and not t.private_pages:
        print(f"trace: nothing known about {t.source}", file=sys.stderr)
        return 2
    served = t.still_served()
    print(
        f"{len(t.pages)} public page(s), {t.private_pages} private, "
        f"{len(served)} place(s) still serving it",
        file=sys.stderr,
    )
    if args.check:
        for line in served:
            print(f"SERVED\t{line}")
        return 1 if served else 0
    return 0


def withdraw_main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="record that a raw source is withdrawn")
    ap.add_argument("source", help="repo-relative raw path")
    ap.add_argument("--reason", default="", help="why; kept in the manifest")
    ap.add_argument("--undo", action="store_true", help="clear the withdrawal")
    ap.add_argument(
        "--plan", action="store_true", help="print retire/rebuild per page; write nothing"
    )
    ap.add_argument(
        "--cleared",
        nargs="+",
        metavar="PAGE",
        help="pages rewritten and passed by ingest-reviewer: take them off rebuild_pending",
    )
    args = ap.parse_args(argv)
    wiki_dir = get_settings().wiki_dir
    if args.plan:
        for row in plan(args.source, wiki_dir):
            print(f"{row.action}\t{row.page}")
        return 0
    if args.cleared:
        cleared, refused = clear_rebuilt(args.source, args.cleared, wiki_dir)
        for page in cleared:
            print(f"cleared\t{page}")
        for line in refused:
            print(f"REFUSED\t{line}")
        return 1 if refused else 0
    if not args.undo and not args.reason.strip():
        print("withdraw: --reason is required", file=sys.stderr)
        return 2
    try:
        withdraw(args.source, args.reason.strip(), undo=args.undo, wiki_dir=wiki_dir)
    except FileNotFoundError:
        print(f"withdraw: no manifest entry and no file: {args.source}", file=sys.stderr)
        return 2
    t = trace(args.source)
    print(f"{'restored' if args.undo else 'withdrawn'}\t{t.source}")
    if not args.undo:
        for row in plan(args.source, wiki_dir):
            print(f"{row.action}\t{row.page}")
        for line in t.still_served():
            print(f"SERVED\t{line}")
    return 0


if __name__ == "__main__":
    sys.exit(trace_main())
