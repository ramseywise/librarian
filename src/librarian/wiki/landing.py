"""Checks and edits that follow a page being written: inbound links, index entry.

`librarian wiki verify <pages>` reports, for each page an ingest wrote, whether another page
links to it and whether `_index.md` lists it (the blocking orphan check of the ingest
protocol). `librarian wiki index-add <pages>` inserts the missing index lines in place,
alphabetically within the page's domain section, and updates the page count.
`librarian wiki see-also <page> --line "- [[X]] — type (note)"` appends backlinks at the end of
the page's `## See Also` without an anchor line, so concurrent writers to one hub page don't
collide: the file is locked while it is rewritten, a target the section already links is
skipped, and a target that does not resolve to a public page, or an unknown type, is refused.
`librarian wiki verify --against HEAD <pages>` also lists the sentences and headings the
committed version had and the working copy no longer has, and exits 1 for any that is lost
without a `--reason "FRAGMENT -- why"` naming it (an ingest or a merge must not drop a claim
silently). Private pages are never indexed and never checked: they are outside every graph rate.
"""

from __future__ import annotations

import argparse
import fcntl
import re
import subprocess
import sys
from dataclasses import dataclass
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path

import frontmatter

from librarian.config import get_settings
from librarian.wiki.common import ANY_TYPED_LINK_RE, CANONICAL_LINK_TYPES, link_name, slugify
from librarian.wiki.telemetry import (
    _link_edges,  # pyright: ignore[reportPrivateUsage]
    _link_index,  # pyright: ignore[reportPrivateUsage]
    _load_page,  # pyright: ignore[reportPrivateUsage]
    _public_pages,  # pyright: ignore[reportPrivateUsage]
)

WIKI_DIR = get_settings().wiki_dir

# Directory name -> heading in _index.md, where the heading is not just the capitalised name.
SECTION_NAMES = {
    "rag": "RAG",
    "mcp": "MCP",
    "llm": "LLM",
    "infra": "Infrastructure",
    "eval": "Evaluation",
}
_PAGE_COUNT_RE = re.compile(r"\*\*(\d+) pages\*\*")
_ENTRY_RE = re.compile(r"^- \[\[(.+?)\]\]")
_SEE_ALSO_RE = re.compile(r"^##\s+See Also\s*$", re.IGNORECASE)
_LINE_LINK_RE = re.compile(r"^-\s*\[\[([^\]]+)\]\]")
_UPDATED_RE = re.compile(r"^updated:.*$", re.MULTILINE)
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")
_WIKILINK_TEXT = re.compile(r"\[\[(?:[^\]|]*\|)?([^\]]+)\]\]")
_WORD = re.compile(r"[\w'.%-]+")

# A committed sentence counts as kept when a working-copy unit scores at least this against it.
# The score is the larger of the word-order ratio and the word-set Dice coefficient. Pinned in
# tests/core/test_wiki_landing_lint.py: a reworded sentence scores 0.73 to 0.82, an unrelated one
# under 0.25. A number that differs between the two is never a match, whatever the score.
REWORD_THRESHOLD = 0.65
_SHORT = 5  # a unit under this many words (a heading, a stub) matches only when identical


@dataclass(frozen=True)
class PageStatus:
    rel: str
    private: bool
    inbound: int
    indexed: bool
    tombstone: bool


def section_heading(directory: str) -> str:
    return SECTION_NAMES.get(directory, directory.replace("-", " ").title())


def _index_titles(index_text: str) -> set[str]:
    return {slugify(m.group(1)) for line in index_text.splitlines() if (m := _ENTRY_RE.match(line))}


def _rel(path: Path, wiki_dir: Path) -> str:
    return path.resolve().relative_to(wiki_dir.resolve()).as_posix()


def verify(paths: list[Path], wiki_dir: Path = WIKI_DIR) -> list[PageStatus]:
    """Inbound-link count and index membership for each page, by path."""
    pages = _public_pages(wiki_dir)
    _, inbound = _link_edges(pages, _link_index(pages))
    index = wiki_dir / "_index.md"
    listed = _index_titles(index.read_text()) if index.is_file() else set()
    out: list[PageStatus] = []
    for path in paths:
        rel = _rel(path, wiki_dir)
        page = _load_page(wiki_dir / rel, wiki_dir)
        private = rel.split("/", 1)[0] == "private"
        out.append(
            PageStatus(
                rel=rel,
                private=private,
                inbound=0 if private else len(inbound.get(rel, ())),
                indexed=private or slugify(page.title) in listed,
                tombstone="tombstone" in page.tags,
            )
        )
    return out


@dataclass(frozen=True)
class Dropped:
    text: str
    reason: str | None = None  # the `--reason` that accounts for it; None when unexplained


def _units(text: str) -> list[str]:
    """Headings and sentences of a page body, frontmatter and code fences left out."""
    body = frontmatter.loads(text).content
    out: list[str] = []
    fenced = False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        line = _WIKILINK_TEXT.sub(r"\1", line.strip())
        line = re.sub(r"^(?:[-*+]|\d+[.)])\s+", "", line)
        if fenced or not line:
            continue
        out += [u.strip() for u in _SENTENCE_SPLIT.split(line) if u.strip()]
    return out


def _words(unit: str) -> list[str]:
    return [w.strip(".'-") for w in _WORD.findall(unit.lower()) if w.strip(".'-")]


def _similarity(old: list[str], new: list[str]) -> float:
    if not old or not new:
        return 0.0
    if {w for w in old if any(c.isdigit() for c in w)} - set(new):
        return 0.0  # a figure the new unit does not carry: a changed claim, not a reworded one
    if min(len(old), len(new)) < _SHORT:
        return float(old == new)  # too few words for overlap to mean "reworded"
    shared = len(set(old) & set(new))
    dice = 2 * shared / (len(set(old)) + len(set(new)))
    return max(SequenceMatcher(None, old, new).ratio(), dice)


def dropped_sentences(
    old: str,
    new: str,
    *,
    threshold: float = REWORD_THRESHOLD,
    reasons: list[tuple[str, str]] | None = None,
) -> list[Dropped]:
    """Sentences and headings of `old` with no match in `new`, in page order.

    A unit matches when it is identical after case and link folding, or when a unit of `new`
    scores `threshold` or more against it (reworded). `reasons` are `(fragment, why)` pairs: a
    lost unit containing a fragment is returned with its reason. Added text never counts.
    """
    kept = [_words(u) for u in _units(new)]
    lost: list[Dropped] = []
    for unit in _units(old):
        words = _words(unit)
        if not words or any(_similarity(words, k) >= threshold for k in kept):
            continue
        why = next((r for frag, r in reasons or [] if frag.casefold() in unit.casefold()), None)
        lost.append(Dropped(unit, why))
    return lost


def committed_text(path: Path, ref: str) -> str | None:
    """The page as `ref` has it; None when the page is not in that commit (a new page)."""
    cwd = path.resolve().parent
    check = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    if check.returncode != 0:
        raise ValueError(f"not a git revision here: {ref}")
    shown = subprocess.run(
        ["git", "show", f"{ref}:./{path.name}"], cwd=cwd, capture_output=True, text=True
    )
    return shown.stdout if shown.returncode == 0 else None


def verify_against(
    paths: list[Path],
    ref: str = "HEAD",
    reasons: list[tuple[str, str]] | None = None,
    wiki_dir: Path = WIKI_DIR,
) -> dict[str, list[Dropped] | None]:
    """Per public page, what `ref` had that the working copy lost; None for a page new since `ref`."""
    out: dict[str, list[Dropped] | None] = {}
    for path in paths:
        rel = _rel(path, wiki_dir)
        if rel.split("/", 1)[0] == "private":
            continue
        old = committed_text(path, ref)
        out[rel] = (
            None if old is None else dropped_sentences(old, path.read_text(), reasons=reasons)
        )
    return out


def add_to_index(paths: list[Path], wiki_dir: Path = WIKI_DIR) -> tuple[list[str], list[str]]:
    """Insert missing index lines. Returns (added titles, problems)."""
    index = wiki_dir / "_index.md"
    lines = index.read_text().splitlines()
    listed = _index_titles("\n".join(lines))
    added: list[str] = []
    problems: list[str] = []
    for path in paths:
        rel = _rel(path, wiki_dir)
        parts = rel.split("/")
        if parts[0] == "private" or len(parts) < 2 or parts[-1].startswith("_"):
            continue
        page = _load_page(wiki_dir / rel, wiki_dir)
        if "tombstone" in page.tags or slugify(page.title) in listed:
            continue
        heading = f"## {section_heading(parts[0])}"
        if heading not in lines:
            problems.append(f"{rel}: no index section {heading!r}; add it by hand")
            continue
        start = lines.index(heading) + 1
        end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
        summary = " ".join(
            str(frontmatter.loads(page.path.read_text()).get("summary") or "").split()
        )
        pos = end
        while pos > start and not lines[pos - 1].strip():
            pos -= 1  # keep the blank line before the next heading
        for i in range(start, pos):
            m = _ENTRY_RE.match(lines[i])
            if m and m.group(1).lower() > page.title.lower():
                pos = i
                break
        lines.insert(pos, f"- [[{page.title}]] — {summary}")
        listed.add(slugify(page.title))
        added.append(page.title)
    if added:
        text = "\n".join(lines) + "\n"
        total = sum(1 for ln in lines if _ENTRY_RE.match(ln))
        index.write_text(_PAGE_COUNT_RE.sub(f"**{total} pages**", text, count=1))
    return added, problems


def add_see_also(
    path: Path, new_lines: list[str], wiki_dir: Path = WIKI_DIR, today: date | None = None
) -> tuple[list[str], list[str]]:
    """Append See Also lines to one page. Returns (added lines, problems or skips)."""
    links = _link_index(_public_pages(wiki_dir))
    self_rel = _rel(path, wiki_dir)
    added: list[str] = []
    notes: list[str] = []
    with path.open("r+") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)  # released when the file closes
        lines = fh.read().splitlines()
        head = next((i for i, ln in enumerate(lines) if _SEE_ALSO_RE.match(ln)), None)
        if head is None:
            while lines and not lines[-1].strip():
                lines.pop()
            lines += ["", "## See Also"]
            head = len(lines) - 1
        end = next(
            (i for i in range(head + 1, len(lines)) if lines[i].startswith("## ")), len(lines)
        )
        present = {
            p.rel
            for ln in lines[head + 1 : end]
            if (m := _LINE_LINK_RE.match(ln)) and (p := links.resolve(m.group(1)))
        }
        pos = end
        while pos > head + 1 and not lines[pos - 1].strip():
            pos -= 1
        for line in new_lines:
            line = line.strip()
            m = _LINE_LINK_RE.match(line)
            if not m:
                notes.append(f"not a '- [[Target]]' line: {line!r}")
                continue
            target = links.resolve(m.group(1))
            if target is None:
                notes.append(f"no public page named [[{link_name(m.group(1))}]]")
                continue
            typed = ANY_TYPED_LINK_RE.match(line)
            if typed and typed.group(2) not in CANONICAL_LINK_TYPES:
                notes.append(f"unknown link type {typed.group(2)!r}: {line!r}")
                continue
            if target.rel == self_rel or target.rel in present:
                notes.append(f"skip, already linked: [[{target.title}]]")
                continue
            lines.insert(pos, line)
            pos += 1
            present.add(target.rel)
            added.append(line)
        if added:
            text = "\n".join(lines) + "\n"
            stamp = f"updated: {(today or date.today()).isoformat()}"
            text = _UPDATED_RE.sub(stamp, text, count=1)
            fh.seek(0)
            fh.write(text)
            fh.truncate()
    return added, notes


def _see_also_main(args: argparse.Namespace) -> int:
    added, notes = add_see_also(args.pages[0], args.line, args.wiki_dir)
    for line in added:
        print(f"added     {line}")
    for note in notes:
        print(f"{'SKIP' if note.startswith('skip') else 'PROBLEM'}   {note}")
    problems = sum(not n.startswith("skip") for n in notes)
    print(f"see-also: {len(added)} added, {problems} problem(s)")
    return 1 if problems else 0


def _verify_main(args: argparse.Namespace) -> int:
    bad = 0
    for st in verify(args.pages, args.wiki_dir):
        if st.private:
            print(f"private   {st.rel} (not indexed, not checked)")
            continue
        problems: list[str] = []
        if st.inbound == 0 and not st.tombstone:
            problems.append("ORPHAN (no inbound link)")
        if not st.indexed and not st.tombstone:
            problems.append("NOT IN _index.md")
        bad += bool(problems)
        status = "FAIL" if problems else "ok  "
        print(f"{status}      {st.rel}  inbound={st.inbound}  {' '.join(problems)}".rstrip())
    lost = 0
    if args.against:
        reasons = [tuple(r.split(" -- ", 1)) for r in args.reason if " -- " in r]
        for r in args.reason:
            if " -- " not in r:
                print(f"PROBLEM   --reason needs 'FRAGMENT -- why': {r!r}")
                bad += 1
        try:
            found = verify_against(args.pages, args.against, reasons, args.wiki_dir)  # type: ignore[arg-type]
        except ValueError as exc:
            print(f"verify: {exc}", file=sys.stderr)
            return 2
        for rel, drops in found.items():
            if drops is None:
                print(f"new       {rel} (not in {args.against})")
            for d in drops or []:
                if d.reason:
                    print(f"DROPPED   {rel}  (accepted: {d.reason})  {d.text}")
                else:
                    lost += 1
                    print(f"LOST      {rel}  {d.text}")
        print(f"verify --against {args.against}: {lost} sentence(s) lost without a reason")
    print(f"verify: {bad} page(s) failing")
    return 1 if bad or lost else 0


def _index_main(args: argparse.Namespace) -> int:
    added, problems = add_to_index(args.pages, args.wiki_dir)
    for title in added:
        print(f"added     {title}")
    for line in problems:
        print(f"PROBLEM   {line}")
    print(f"index-add: {len(added)} added, {len(problems)} problem(s)")
    return 1 if problems else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name, func, help_ in (
        ("verify", _verify_main, "orphan and index check for pages an ingest wrote"),
        ("index-add", _index_main, "insert missing pages into _index.md"),
    ):
        sub = commands.add_parser(name, help=help_)
        sub.add_argument("pages", nargs="+", type=Path)
        sub.add_argument("--wiki-dir", type=Path, default=WIKI_DIR)
        sub.set_defaults(func=func)
        if name == "verify":
            sub.add_argument(
                "--against",
                metavar="REF",
                help="also list sentences REF had that the page lost; exit 1 unless explained",
            )
            sub.add_argument(
                "--reason",
                action="append",
                default=[],
                help="'FRAGMENT -- why': accepts a lost sentence containing FRAGMENT (repeatable)",
            )
    sub = commands.add_parser("see-also", help="append backlinks to a page's See Also")
    sub.add_argument("pages", nargs=1, type=Path, metavar="page")
    sub.add_argument("--line", action="append", required=True, help="'- [[X]] — type (note)'")
    sub.add_argument("--wiki-dir", type=Path, default=WIKI_DIR)
    sub.set_defaults(func=_see_also_main)
    args = parser.parse_args(argv)
    missing = [str(p) for p in args.pages if not p.is_file()]
    if missing:
        print(f"{args.command}: not found: {' '.join(missing)}", file=sys.stderr)
        return 2
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
