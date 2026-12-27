"""Reading and listing pages: `read_page`, `list_domain`, `list_pages`, `domain_briefing`.

Filesystem operations apart from backlink counts, which come from the index. Every path that
serves page text excludes `data/wiki/private/` here, once, for the MCP tools and the chat agent.
"""

from __future__ import annotations

import glob
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from librarian.retrieval import corpus, index, sections
from librarian.retrieval.page_text import disputed_marker, neutralize_tags
from librarian.wiki.common import parse_frontmatter, slugify, text_aliases

# Courses are far bigger than wiki domains: a whole subject is megabytes of context. The
# largest AI Engineering module is under this limit.
COURSE_BRIEFING_MAX_CHARS = 1_000_000
# About 20k tokens: MCP clients cut or refuse longer tool results (Claude Code at 25k tokens).
LISTING_MAX_CHARS = 80_000
# The most `get_domain_briefing` returns over MCP (about 25k tokens). Above the smallest public
# domain (about 84k characters), so a small domain is still one call; a larger one becomes an
# outline plus the best-linked pages that fit.
MCP_BRIEFING_MAX_CHARS = 100_000


def _fit(entries: list[str], narrow: str) -> str:
    """Join listing entries up to LISTING_MAX_CHARS, saying how many were left out."""
    used = 0
    for i, entry in enumerate(entries):
        used += len(entry) + 1
        if used > LISTING_MAX_CHARS:
            return "\n".join(entries[:i]) + f"\n\n[{len(entries) - i} more not shown. {narrow}]"
    return "\n".join(entries)


def _pages_formerly_named(slug: str) -> list[Path]:
    """Public pages with `slug` among their aliases. Reads every page, so only after a slug miss."""
    return [
        page
        for page in corpus.wiki_pages()
        if any(slugify(alias) == slug for alias in text_aliases(page.read_text(encoding="utf-8")))
    ]


@dataclass(frozen=True)
class PageRead:
    """What a page lookup produced. `text` is what the caller is shown either way: the page (or
    one section of it), or the sentence saying why there is none. Code reads `status`, never the
    wording. A private page is `not_found`, the same as one that does not exist."""

    status: Literal["found", "not_found", "ambiguous", "no_section"]
    text: str
    # The wiki page the name resolved to. None for a miss and for a lesson.
    path: Path | None = None

    @property
    def found(self) -> bool:
        return self.status == "found"


def _read_lesson(ref: str, not_found: PageRead) -> PageRead:
    """Serve a `course/<relative path>` ref (`.md` optional) from inside the course root only.

    Only COURSES_DIR counts here, so `course/../wiki/...` fails even for a public wiki page.
    """
    # lstrip keeps `course//etc/passwd` relative: an absolute part would replace the root.
    target = corpus.COURSES_DIR / ref.removeprefix(corpus.COURSE_DOMAIN).lstrip("/")
    if target.suffix != ".md":
        target = target.with_name(f"{target.name}.md")
    try:
        inside = target.resolve().is_relative_to(corpus.COURSES_DIR.resolve())
        readable = inside and target.is_file() and not corpus.is_private(target)
    except (OSError, RuntimeError, ValueError):
        readable = False
    if not readable:
        corpus.log_retrieval("read_page", path=ref, found=False, course=True)
        return not_found
    corpus.log_retrieval("read_page", path=str(target), found=True, course=True)
    return PageRead("found", target.read_text(encoding="utf-8", errors="replace"))


def present(read: PageRead) -> str:
    """What a model is shown of a lookup: tag-shaped text neutralised, a disputed page marked.

    A lesson is served as written. A miss, an ambiguous match and a missing section are
    sentences of ours, but they echo a page title or the caller's argument, so they are
    neutralised too; only a found page is marked.
    """
    if read.found and read.path is None:
        # A lesson is authored here, not compiled from scraped sources, and its code samples
        # carry real tags (`<doc id=...>`), so it is served as written.
        return read.text
    text = neutralize_tags(read.text)
    if not read.found or read.path is None:
        return text
    meta = _frontmatter_of(read.path)
    mark = disputed_marker(meta.get("title", read.path.stem), meta.get("tags", []))
    return f"{mark}\n\n{text}" if mark else text


def read_page(path_or_title: str) -> str:
    """`lookup_page`, as text only: what the MCP tool returns, where a miss reads as a sentence."""
    return present(lookup_page(path_or_title))


def lookup_page(path_or_title: str) -> PageRead:
    """Resolve a page by path, wiki-relative path, slug, or title and return its text.

    `<page>#<heading>` returns only the section holding that heading (a heading's text or a
    full `H2 › H3` path), under the page title: what search names as a result's best section.
    """
    base, sep, heading = path_or_title.partition("#")
    if not sep or not base.strip() or not heading.strip():
        return _read_whole(path_or_title)
    whole = _read_whole(base.strip())
    if not whole.found:
        return whole
    text = whole.text
    section = sections.find_section(text, heading)
    title = parse_frontmatter(text).get("title", base.strip())
    if section is None:
        names = [s.heading_path for s in sections.split_sections(text) if s.heading_path]
        listing = "\n".join(f"  - {n}" for n in names) or "  (the page has no headed sections)"
        return PageRead(
            "no_section", f"No section {heading.strip()!r} in {title!r}. Its sections:\n{listing}"
        )
    return PageRead("found", f"# {title}\n\n{section.text}", whole.path)


def _read_whole(path_or_title: str) -> PageRead:
    """Resolve a page by path, wiki-relative path, slug, or title and return its text.

    The single page-read core — the read_page MCP tool and the chat agent both
    call this, so private exclusion and telemetry are enforced in one place.
    Lessons are reached by `course/<relative path>` or by the absolute path search returns.
    Slug and title lookup stays wiki-only: a loose match over 749 lessons would turn a
    clean miss, or a unique wiki match, into a wrong or ambiguous answer.
    """
    # Private pages are indistinguishable from missing ones — a distinct "denied"
    # message would itself confirm the page exists.
    not_found = PageRead(
        "not_found", f"Page not found: {path_or_title!r}. Run search_wiki to find the right path."
    )

    if corpus.is_course_domain(path_or_title):
        return _read_lesson(path_or_title, not_found)

    wiki_dir = corpus.WIKI_DIR
    candidate = Path(path_or_title)
    if candidate.is_file():
        resolved = candidate.resolve()
        if resolved.is_relative_to(corpus.COURSES_DIR.resolve()):
            ref = (
                f"{corpus.COURSE_DOMAIN}/"
                f"{resolved.relative_to(corpus.COURSES_DIR.resolve()).as_posix()}"
            )
            return _read_lesson(ref, not_found)
        if not resolved.is_relative_to(wiki_dir.resolve()):
            corpus.log_retrieval("read_page", path=str(candidate), found=False, outside_wiki=True)
            return not_found
        if corpus.is_private(candidate):
            corpus.log_retrieval("read_page", path=str(candidate), found=False, private=True)
            return not_found
        corpus.log_retrieval("read_page", path=str(candidate), found=True)
        return PageRead("found", candidate.read_text(encoding="utf-8"), candidate)

    wiki_candidate = wiki_dir / path_or_title
    if wiki_candidate.is_file():
        if not wiki_candidate.resolve().is_relative_to(wiki_dir.resolve()):
            corpus.log_retrieval(
                "read_page", path=str(wiki_candidate), found=False, outside_wiki=True
            )
            return not_found
        if corpus.is_private(wiki_candidate):
            corpus.log_retrieval("read_page", path=str(wiki_candidate), found=False, private=True)
            return not_found
        corpus.log_retrieval("read_page", path=str(wiki_candidate), found=True)
        return PageRead("found", wiki_candidate.read_text(encoding="utf-8"), wiki_candidate)

    slug = slugify(path_or_title)
    # An empty slug (a title of only punctuation) would make the pattern `**.md`, which rglob rejects.
    matches = (
        [p for p in wiki_dir.rglob(f"*{glob.escape(slug)}*.md") if not corpus.is_private(p)]
        if slug
        else []
    )
    if not matches:
        matches = _pages_formerly_named(slug)
    if not matches:
        corpus.log_retrieval("read_page", path=path_or_title, found=False)
        return not_found

    if len(matches) == 1:
        corpus.log_retrieval("read_page", path=str(matches[0]), found=True)
        return PageRead("found", matches[0].read_text(encoding="utf-8"), matches[0])

    corpus.log_retrieval(
        "read_page", path=path_or_title, found=False, ambiguous=True, n_matches=len(matches)
    )
    # Relative to the wiki: read_page accepts that form, and a remote caller has no use for (and no
    # business seeing) where the files sit on the server.
    paths = "\n".join(f"  - {m.relative_to(wiki_dir)}" for m in matches[:10])
    return PageRead(
        "ambiguous", f"Multiple pages match {path_or_title!r}. Be more specific:\n{paths}"
    )


def _unknown_domain(domain: str) -> str:
    valid = ", ".join(corpus.wiki_domains() + corpus.course_domains())
    return f"Unknown domain: {domain!r}. Valid domains: {valid}"


def _frontmatter_of(path: Path) -> dict:
    """Frontmatter of a page, {} when the file is absent."""
    if not path.is_file():
        return {}
    return parse_frontmatter(path.read_text(encoding="utf-8", errors="ignore"))


def _course_line(page: Path) -> str:
    meta = _frontmatter_of(page)
    return (
        f"- **{meta.get('title', page.stem)}** (`{corpus.course_ref(page)}`)\n"
        f"  {meta.get('summary', '')}"
    )


def _list_course_domain(domain: str) -> str:
    """Courses for `course`, modules for `course/<subject>`, lessons for anything deeper."""
    root = corpus.resolve_course_dir(domain)
    if root is None:
        return _unknown_domain(domain)
    depth = len(root.relative_to(corpus.COURSES_DIR).parts)
    label = (
        f"{corpus.COURSE_DOMAIN}/{root.relative_to(corpus.COURSES_DIR).as_posix()}"
        if depth
        else corpus.COURSE_DOMAIN
    )

    if depth < 2:
        meta_file = "_module.md" if depth else "_course.md"
        kind = "module" if depth else "course"
        lines = []
        for child in sorted(d for d in root.iterdir() if d.is_dir()):
            n_lessons = len(corpus.course_pages(child))
            if not n_lessons:
                continue
            meta = _frontmatter_of(child / meta_file)
            lines.append(
                f"- **{meta.get('title', child.name)}** (`{label}/{child.name}`) · "
                f"{n_lessons} lesson(s)\n  {meta.get('summary', '')}"
            )
        corpus.log_retrieval("list_domain", domain=domain, n_results=len(lines))
        if not lines:
            return f"No pages found in domain '{domain}'"
        return f"**{len(lines)} {kind}(s) in `{label}`**:\n\n" + "\n".join(lines)

    lessons = sorted(corpus.course_pages(root))
    corpus.log_retrieval("list_domain", domain=domain, n_results=len(lessons))
    if not lessons:
        return f"No pages found in domain '{domain}'"
    lines = [_course_line(p) for p in lessons]
    return f"**{len(lines)} lesson(s) in `{label}`**:\n\n" + "\n".join(lines)


def _backlink_counts() -> dict[str, int]:
    """Backlink count per indexed page path; {} when the index cannot be read."""
    con = index.open_index()
    bl_map: dict[str, int] = {}
    try:
        for path, bl in con.execute("SELECT path, backlinks FROM pages").fetchall():
            bl_map[path] = bl
    except Exception:
        pass
    finally:
        con.close()
    return bl_map


def list_domain(domain: str) -> str:
    """List all pages in a domain directory, ordered by backlink count.

    Filesystem listing plus backlink counts from the index. `course` lists the courses,
    `course/<subject>` its modules, `course/<subject>/<module>` its lessons.
    """
    if corpus.is_course_domain(domain):
        return _list_course_domain(domain)

    domain_dir = corpus.resolve_domain_dir(domain)
    if domain_dir is None:
        return _unknown_domain(domain)

    pages = corpus.domain_pages(domain_dir)
    if not pages:
        return f"No pages found in domain '{domain}'"

    bl_map = _backlink_counts()

    results = []
    for page in pages:
        text = page.read_text(encoding="utf-8", errors="ignore")
        meta = parse_frontmatter(text)
        page_tags = meta.get("tags", [])
        bl = bl_map.get(str(page), 0)
        results.append(
            (
                bl,
                (
                    f"- **{meta.get('title', page.stem)}** (`{corpus.wiki_ref(page)}`) · ↑{bl} backlinks\n"
                    f"  Tags: {', '.join(page_tags) or 'none'}\n"
                    f"  {meta.get('summary', '')}"
                ),
            )
        )

    results.sort(key=lambda x: x[0], reverse=True)
    corpus.log_retrieval("list_domain", domain=domain, n_results=len(results))
    header = f"**{len(results)} page(s) in `data/wiki/{domain}/`** (sorted by backlinks):\n\n"
    return header + _fit([r[1] for r in results], "Use search_wiki with this domain.")


def list_pages(tag: str = "", directory: str = "") -> str:
    """List wiki pages and course lessons, optionally filtered by tag or directory.

    Raises ValueError for a `directory` that is absolute or climbs out of the wiki.
    """
    wiki_dir = corpus.WIKI_DIR
    lessons: list[Path] = []
    if directory:
        if ".." in directory or directory.startswith("/"):
            raise ValueError(f"Invalid directory: {directory!r}")
        search_dir = wiki_dir / directory
        if not search_dir.resolve().is_relative_to(wiki_dir.resolve()):
            raise ValueError(f"Directory escapes wiki root: {directory!r}")
    else:
        search_dir = wiki_dir
        lessons = corpus.course_pages()
    pages = [
        p
        for p in search_dir.rglob("*.md")
        if not p.name.startswith("_") and not corpus.is_private(p)
    ]
    if directory and corpus.is_course_domain(directory):
        course_dir = corpus.resolve_course_dir(directory)
        lessons = corpus.course_pages(course_dir) if course_dir else []
        pages = []

    bl_map = _backlink_counts()

    results = []
    for page in sorted(pages):
        text = page.read_text(encoding="utf-8", errors="ignore")
        meta = parse_frontmatter(text)
        page_tags = meta.get("tags", [])

        if tag and tag not in page_tags:
            continue

        bl = bl_map.get(str(page), 0)
        results.append(
            f"- **{meta.get('title', page.stem)}** (`{corpus.wiki_ref(page)}`) · ↑{bl}\n"
            f"  Tags: {', '.join(page_tags) or 'none'}\n"
            f"  {meta.get('summary', '')}"
        )

    for lesson in sorted(lessons):
        meta = _frontmatter_of(lesson)
        if tag and tag not in meta.get("tags", []):
            continue
        results.append(_course_line(lesson))

    if not results:
        return (
            "No pages found"
            + (f" with tag '{tag}'" if tag else "")
            + (f" in '{directory}'" if directory else "")
        )

    corpus.log_retrieval("list_pages", tag=tag, directory=directory, n_results=len(results))
    header = f"**{len(results)} page(s)**" + (f" tagged '{tag}'" if tag else "") + ":\n\n"
    if not (tag or directory) and sum(map(len, results)) > LISTING_MAX_CHARS:
        return header + _directory_counts(pages, lessons)
    return header + _fit(results, "Narrow with `directory` or `tag`, or use search_wiki.")


def _directory_counts(pages: list[Path], lessons: list[Path]) -> str:
    """What an unfiltered listing shows when every page would not fit: where the pages are."""
    counts = Counter(Path(corpus.wiki_ref(p)).parent.as_posix() for p in pages)
    refs = [Path(corpus.course_ref(p)) for p in lessons]
    counts.update("/".join(ref.parent.parts[:3]) for ref in refs)
    lines = [f"- `{d}`: {n}" for d, n in sorted(counts.items()) if d != "."]
    return "Too many to list. Call list_pages with one of these as `directory`:\n\n" + "\n".join(
        lines
    )


def domain_briefing(domain: str) -> str:
    """All pages of a domain concatenated, ordered decisions → patterns → concepts.

    `course/<subject>/<module>` briefs one course module; larger course scopes are refused
    when they exceed COURSE_BRIEFING_MAX_CHARS.
    """
    if corpus.is_course_domain(domain):
        course_dir = corpus.resolve_course_dir(domain)
        if course_dir is None:
            return _unknown_domain(domain)
        pages = sorted(corpus.course_pages(course_dir))
        size = sum(p.stat().st_size for p in pages)
        if size > COURSE_BRIEFING_MAX_CHARS:
            return (
                f"Domain '{domain}' is too large to brief ({len(pages)} lessons, {size} bytes). "
                f"Use list_domain to pick a module, or search_wiki with this domain."
            )
    else:
        domain_dir = corpus.resolve_domain_dir(domain)
        if domain_dir is None:
            return _unknown_domain(domain)
        pages = corpus.domain_pages(domain_dir)
    if not pages:
        return f"No pages found in domain '{domain}'"

    type_order = {
        "decision": 0,
        "pattern": 1,
        "comparison": 2,
        "concept": 3,
        "reference": 4,
        "project": 5,
    }
    bl_map = _backlink_counts()
    parsed = []
    for page in pages:
        text = page.read_text(encoding="utf-8", errors="ignore")
        meta = parse_frontmatter(text)
        tags = meta.get("tags", [])
        type_tag = next((t for t in tags if t in type_order), "concept")
        title = meta.get("title", page.stem)
        ref = corpus.course_ref(page) if corpus.is_course_domain(domain) else corpus.wiki_ref(page)
        full = f"{'=' * 60}\n# {neutralize_tags(title)}\n{'=' * 60}\n\n"
        mark = disputed_marker(title, tags)
        full += (f"{mark}\n\n" if mark else "") + neutralize_tags(text)
        outline = (
            f"- **{neutralize_tags(title)}** (`{ref}`) · ↑{bl_map.get(str(page), 0)}"
            + (f" · {mark}" if mark else "")
            + f"\n  {neutralize_tags(meta.get('summary', ''))}"
        )
        parsed.append(
            {
                "order": (type_order.get(type_tag, 3), title),
                "bl": bl_map.get(str(page), 0),
                "ref": ref,
                "full": full,
                "outline": outline,
            }
        )

    parsed.sort(key=lambda x: x["order"])
    corpus.log_retrieval("get_domain_briefing", domain=domain, n_pages=len(parsed))
    header = (
        f"# Domain Briefing: {domain.upper()}\n"
        f"{len(parsed)} pages · use read_page for any individual page\n\n"
    )
    joined = "\n\n".join(p["full"] for p in parsed)
    if len(header) + len(joined) <= MCP_BRIEFING_MAX_CHARS:
        return header + joined
    return _capped_briefing(domain, parsed)


def _capped_briefing(domain: str, parsed: list[dict]) -> str:
    """A domain too large for one result: the best-linked pages in full, an outline of the rest.

    Every page is either in full or named under "not shown", with its title and summary while
    they fit and by `read_page` path alone after that; the whole result stays under
    MCP_BRIEFING_MAX_CHARS. Best linked means most backlinks, so a cut keeps the hubs.
    """
    cap = MCP_BRIEFING_MAX_CHARS
    n = len(parsed)
    footer_room = 600  # the closing line and the headings
    ranked = sorted(parsed, key=lambda p: (-p["bl"], p["order"]))
    outline_total = sum(len(p["outline"]) + 1 for p in ranked)
    head = (
        f"# Domain Briefing: {domain.upper()}\n"
        f"{n} pages, too many to return in full: pages are in full below up to a size limit, "
        f"the rest are listed with their path for read_page\n\n"
    )
    room = cap - len(head) - footer_room
    full_refs: set[str] = set()
    if outline_total <= room:
        spare = room - outline_total
        for p in ranked:
            gain = len(p["full"]) + 2 - (len(p["outline"]) + 1)
            if gain <= spare:
                full_refs.add(p["ref"])
                spare -= gain
    shown = [p for p in sorted(parsed, key=lambda p: p["order"]) if p["ref"] in full_refs]
    rest = [p for p in ranked if p["ref"] not in full_refs]

    lines: list[str] = []
    used = 0
    for p in rest:
        # Detailed outline lines while they fit, then bare paths, then a count.
        line = p["outline"] if outline_total <= room else f"- `{p['ref']}`"
        if outline_total > room and used + len(p["outline"]) + 1 <= room // 2:
            line = p["outline"]
        if used + len(line) + 1 > room:
            break
        lines.append(line)
        used += len(line) + 1
    unlisted = len(rest) - len(lines)

    out = head
    if shown:
        out += "\n\n".join(p["full"] for p in shown) + "\n\n"
    if rest:
        out += f"## Not shown in full ({len(rest)} pages)\n\n" + "\n".join(lines) + "\n\n"
        out += f"{len(rest)} pages not shown; read_page(<path>) for each."
        if unlisted:
            out += (
                f" {unlisted} of them are not listed above for size: "
                f"list_domain({domain!r}) lists them."
            )
    return out[:cap]
