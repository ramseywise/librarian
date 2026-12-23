"""Post-ingest relinking pass.

Discovers missing semantic links between wiki pages after an ingest cycle.
Run after all pages are created/updated:

    uv run --extra api librarian wiki relink [--threshold 0.65] [--suggest-threshold 0.55] [--dry-run]

Requires the `api` optional dependency group (numpy, sentence-transformers, scikit-learn).

Suggest-only: this pass never modifies a wiki page. Every candidate it finds is a
proposal for human review; the only files it writes are the two suggestion files.

Produces:
- data/wiki/_relink_suggestions.md (auto-tier, mid-tier, and orphan-backfill candidates)
- data/wiki/_bridge_suggestions.md (cross-domain gaps)
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import TYPE_CHECKING, Any

import frontmatter

from librarian.config import get_settings
from librarian.wiki.common import (
    WIKILINK_RE,
    LinkEntry,
    LinkIndex,
    fm,
    page_aliases,
    page_tags,
    resolve_link,
)

if TYPE_CHECKING:
    import numpy as np
    from numpy.typing import NDArray

REPO_ROOT = get_settings().root
WIKI_DIR = get_settings().wiki_dir


def _domain_tag_set() -> set[str]:
    """Domain tags derived from disk (directories under data/wiki/, minus private/), the
    same rule as librarian.wiki.parser and the MCP server. A hardcoded copy here had
    drifted: it missed context, foundations, interview, prompting and others, so shared
    domain tags on those pages were scored as if they were topical tags."""
    if not WIKI_DIR.is_dir():
        return set()
    return {d.name for d in WIKI_DIR.iterdir() if d.is_dir() and d.name != "private"}


TYPE_TAGS = {"concept", "pattern", "decision", "project", "comparison", "reference", "conflict"}


@dataclass
class PageInfo:
    path: Path
    stem: str
    title: str
    tags: list[str]
    domain: str
    type_tag: str
    aliases: list[str] = field(default_factory=list)
    outgoing_links: set[str] = field(default_factory=set)
    incoming_links: set[str] = field(default_factory=set)


@dataclass
class RelinkReport:
    auto_candidates: list[tuple[str, str, float]]  # (source_stem, target_stem, adjusted_score)
    suggested: list[tuple[str, str, float]]
    orphan_candidates: list[tuple[str, str, float]]  # (hub_stem, orphan_stem, raw_cosine)
    bridge_gaps: list[tuple[str, str, int]]  # (domain_a, domain_b, cross_link_count)


def load_pages() -> dict[str, PageInfo]:
    pages: dict[str, PageInfo] = {}
    for md_file in sorted(WIKI_DIR.rglob("*.md")):
        if md_file.name.startswith("_"):
            continue
        # _relink_suggestions.md is tracked and the repo is public, so private pages
        # must never become a source or target of a suggestion.
        if "private" in md_file.relative_to(WIKI_DIR).parts:
            continue
        post = frontmatter.load(md_file)
        title = fm(post).get("title") or md_file.stem
        tags = page_tags(fm(post))
        if "tombstone" in tags:  # retired: its successor carries the content
            continue
        domain = md_file.relative_to(WIKI_DIR).parts[0]
        type_tag = next((t for t in tags if t in TYPE_TAGS), "concept")

        pages[md_file.stem] = PageInfo(
            path=md_file,
            stem=md_file.stem,
            title=title,
            tags=tags,
            domain=domain,
            type_tag=type_tag,
            aliases=page_aliases(post.metadata),
        )
    return pages


def build_link_graph(pages: dict[str, PageInfo]) -> None:
    index = LinkIndex(
        LinkEntry(
            key=stem,
            path=str(info.path.relative_to(WIKI_DIR)),
            stem=stem,
            title=info.title,
            aliases=tuple(info.aliases),
        )
        for stem, info in pages.items()
    )
    for stem, info in pages.items():
        content = info.path.read_text()
        for match in WIKILINK_RE.finditer(content):
            target_stem = resolve_link(match.group(1), index)
            if target_stem is not None and target_stem != stem:
                info.outgoing_links.add(target_stem)
                pages[target_stem].incoming_links.add(stem)


def compute_adjusted_score(
    base_score: float,
    source: PageInfo,
    target: PageInfo,
    domain_tags: set[str] | None = None,
) -> float:
    score = base_score
    if domain_tags is None:
        domain_tags = _domain_tag_set()
    if source.domain == target.domain:
        score += 0.1
    shared_tags = set(source.tags) & set(target.tags) - domain_tags - TYPE_TAGS
    score += 0.05 * len(shared_tags)
    type_set = {source.type_tag, target.type_tag}
    if "pattern" in type_set and "concept" in type_set:
        score += 0.1
    return score


def rank_candidates(
    stem: str,
    pages: dict[str, PageInfo],
    sim: NDArray[np.floating[Any]],
    id_to_idx: dict[str, int],
    domain_tags: set[str],
    suggest_threshold: float,
    k: int = 5,
) -> list[tuple[str, float]]:
    """The top-`k` unlinked pages for `stem` as (stem, adjusted score), best first.

    The one ranker: `relink` thresholds its output into tiers and `relink_eval` measures it.
    `sim` is a cosine matrix indexed through `id_to_idx`; a pair linked either way is skipped
    and a pair whose raw cosine is more than 0.15 under `suggest_threshold` is never scored.
    """
    info = pages[stem]
    idx = id_to_idx[stem]
    already_linked = info.outgoing_links | info.incoming_links
    candidates: list[tuple[str, float]] = []
    for other_stem, other_idx in id_to_idx.items():
        if other_stem == stem or other_stem not in pages or other_stem in already_linked:
            continue
        base = float(sim[idx, other_idx])
        if base < suggest_threshold - 0.15:
            continue
        candidates.append(
            (other_stem, compute_adjusted_score(base, info, pages[other_stem], domain_tags))
        )
    candidates.sort(key=lambda x: -x[1])
    return candidates[:k]


def load_similarity() -> tuple[NDArray[np.floating[Any]], dict[str, int]]:
    """Cosine matrix over every embedded page and the stem -> row index map; empty under 2 pages."""
    import numpy as np

    from librarian.retrieval.embeddings import compute_embeddings

    page_ids, vecs = compute_embeddings()
    if len(page_ids) < 2:
        return np.zeros((0, 0), dtype=np.float32), {}
    unit = vecs / np.maximum(np.linalg.norm(vecs, axis=1, keepdims=True), 1e-12)
    return unit @ unit.T, {pid: i for i, pid in enumerate(page_ids)}


def relink(
    pages: dict[str, PageInfo],
    auto_threshold: float = 0.65,
    suggest_threshold: float = 0.55,
    changed_pages: list[str] | None = None,
    dry_run: bool = False,
) -> RelinkReport:
    from sklearn.metrics.pairwise import cosine_similarity

    from librarian.retrieval.embeddings import compute_embeddings

    page_ids, vecs = compute_embeddings()
    if len(page_ids) < 2:
        return RelinkReport([], [], [], [])

    sim = cosine_similarity(vecs)
    id_to_idx = {pid: i for i, pid in enumerate(page_ids)}

    scope = set(changed_pages) if changed_pages else set(pages.keys())
    domain_tags = _domain_tag_set()  # once per run, not per scored pair

    auto_candidates: list[tuple[str, str, float]] = []
    suggested: list[tuple[str, str, float]] = []

    for stem in scope:
        if stem not in pages or stem not in id_to_idx:
            continue
        top_5 = rank_candidates(stem, pages, sim, id_to_idx, domain_tags, suggest_threshold)

        for target_stem, score in top_5:
            if score >= auto_threshold:
                auto_candidates.append((stem, target_stem, score))
            elif score >= suggest_threshold:
                suggested.append((stem, target_stem, score))

    # Orphan backfill: pages with zero incoming links
    orphan_candidates: list[tuple[str, str, float]] = []
    for stem, info in pages.items():
        if info.incoming_links:
            continue
        if stem not in id_to_idx:
            continue
        idx = id_to_idx[stem]
        best_hub: str | None = None
        best_score = 0.0
        for other_stem, other_idx in id_to_idx.items():
            if other_stem == stem or other_stem not in pages:
                continue
            if not pages[other_stem].incoming_links:
                continue
            score = float(sim[idx, other_idx])
            if score > best_score:
                best_score = score
                best_hub = other_stem
        if best_hub and best_score > 0.3:
            orphan_candidates.append((best_hub, stem, best_score))

    # Bridge gap detection
    bridge_gaps = detect_bridge_gaps(pages)

    report = RelinkReport(
        auto_candidates=auto_candidates,
        suggested=suggested,
        orphan_candidates=orphan_candidates,
        bridge_gaps=bridge_gaps,
    )

    # Write suggestions file — any candidate tier is enough to warrant one.
    if (auto_candidates or suggested or orphan_candidates) and not dry_run:
        write_suggestions(report, pages)

    if bridge_gaps and not dry_run:
        write_bridge_suggestions(bridge_gaps, pages)

    return report


def detect_bridge_gaps(pages: dict[str, PageInfo]) -> list[tuple[str, str, int]]:
    domain_pages: dict[str, list[str]] = defaultdict(list)
    for stem, info in pages.items():
        domain_pages[info.domain].append(stem)

    cross_links: dict[tuple[str, str], int] = defaultdict(int)
    for info in pages.values():
        for target in info.outgoing_links:
            if target in pages:
                src_domain = info.domain
                tgt_domain = pages[target].domain
                if src_domain != tgt_domain:
                    pair = (min(src_domain, tgt_domain), max(src_domain, tgt_domain))
                    cross_links[pair] += 1

    gaps: list[tuple[str, str, int]] = []
    domains = [d for d, ps in domain_pages.items() if len(ps) >= 5]
    for i, d1 in enumerate(domains):
        for d2 in domains[i + 1 :]:
            pair = (min(d1, d2), max(d1, d2))
            count = cross_links.get(pair, 0)
            if count < 3:
                gaps.append((pair[0], pair[1], count))

    gaps.sort(key=lambda x: x[2])
    return gaps


_ENTRY_RE = re.compile(
    r"^- \[\[(.+?)\]\] → \[\[(.+?)\]\].*?(?:first seen (\d{4}-\d{2}-\d{2}))?\s*$"
)
_UPDATED_RE = re.compile(r"^updated: (\d{4}-\d{2}-\d{2})\s*$", re.MULTILINE)


def _first_seen(path: Path) -> dict[tuple[str, str], str]:
    """(source title, target title) -> date the pair first appeared in the existing file.

    Entries written before dates were recorded take the file's own `updated:` date, the
    earliest evidence there is. A missing or unreadable file gives `{}`.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return {}
    fallback = m.group(1) if (m := _UPDATED_RE.search(text)) else date.today().isoformat()
    seen: dict[tuple[str, str], str] = {}
    for line in text.splitlines():
        if m := _ENTRY_RE.match(line):
            seen.setdefault((m.group(1), m.group(2)), m.group(3) or fallback)
    return seen


def write_suggestions(report: RelinkReport, pages: dict[str, PageInfo]) -> None:
    """Rewrite `_relink_suggestions.md`, keeping each surviving pair's first-seen date.

    The stale-suggestion lint (CLAUDE.md, 14 days) reads those dates. A pair the user deleted
    is not remembered: it comes back as new on the next run if it still scores above threshold.
    """
    target_file = WIKI_DIR / "_relink_suggestions.md"
    seen = _first_seen(target_file)
    today = date.today().isoformat()

    def _title(stem: str) -> str:
        return pages[stem].title if stem in pages else stem

    def _section(
        heading: str,
        blurb: list[str],
        entries: list[tuple[str, str, float]],
        score_label: str,
    ) -> list[str]:
        # An empty section reads as "checked, found nothing" — omit it instead.
        if not entries:
            return []
        out = [f"## {heading}", ""]
        out.extend(blurb)
        for source, target, score in sorted(entries, key=lambda x: -x[2]):
            src_title, tgt_title = _title(source), _title(target)
            first = seen.get((src_title, tgt_title), today)
            out.append(
                f"- [[{src_title}]] → [[{tgt_title}]] ({score_label}: {score:.3f})"
                f" · first seen {first}"
            )
        out.append("")
        return out

    lines = [
        "---",
        "title: Relink Suggestions",
        f"updated: {date.today().isoformat()}",
        "---",
        "",
        "# Relink Suggestions",
        "",
        "Candidates from the post-ingest relink pass. The relinker does not modify wiki",
        "pages — every entry here is a proposal. Add the good ones as **typed** links",
        "(`- [[Page]] — extends`); dismiss the rest by deleting the entry.",
        "",
    ]

    lines.extend(
        _section(
            "Auto-Link Candidates (score ≥ 0.65)",
            [
                "Formerly written directly to pages. Highest-confidence pairs — still",
                "untyped proposals.",
                "",
            ],
            report.auto_candidates,
            "score",
        )
    )
    lines.extend(
        _section(
            "Relink Candidates (0.55 ≤ score < 0.65)",
            [],
            report.suggested,
            "score",
        )
    )
    lines.extend(
        _section(
            "Orphan Backfill (raw cosine ≥ 0.3)",
            [
                "Pages with zero incoming links, paired with their nearest linked hub. Add",
                "the link to the **hub** page's See Also, pointing at the orphan.",
                "",
            ],
            report.orphan_candidates,
            "cosine",
        )
    )

    target_file.write_text("\n".join(lines))


def write_bridge_suggestions(gaps: list[tuple[str, str, int]], pages: dict[str, PageInfo]) -> None:
    lines = [
        "---",
        "title: Bridge Suggestions",
        f"updated: {date.today().isoformat()}",
        "---",
        "",
        "# Bridge Suggestions",
        "",
        "Domain pairs below have >5 pages each but fewer than 3 cross-domain links.",
        "Consider creating a bridge page or adding cross-references.",
        "",
    ]
    for d1, d2, count in gaps:
        lines.append(f"## {d1} ↔ {d2} ({count} cross-links)")
        d1_pages = [s for s, p in pages.items() if p.domain == d1]
        d2_pages = [s for s, p in pages.items() if p.domain == d2]
        lines.append(f"  - {d1}: {len(d1_pages)} pages")
        lines.append(f"  - {d2}: {len(d2_pages)} pages")
        lines.append("")
    lines.append("")

    (WIKI_DIR / "_bridge_suggestions.md").write_text("\n".join(lines))


def main(argv: list[str] | None = None) -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Post-ingest relinking pass")
    parser.add_argument("--threshold", type=float, default=0.65, help="Auto-link threshold")
    parser.add_argument(
        "--suggest-threshold", type=float, default=0.55, help="Suggestion threshold"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Report to stdout only; do not write the suggestion files",
    )
    parser.add_argument("--changed", nargs="*", help="Only relink these page stems (default: all)")
    args = parser.parse_args(argv)

    print("Loading wiki pages...")
    pages = load_pages()
    print(f"  {len(pages)} pages found")

    print("Building link graph...")
    build_link_graph(pages)
    orphans = [s for s, p in pages.items() if not p.incoming_links]
    print(f"  {len(orphans)} orphan pages")

    print("Computing semantic similarity and relinking...")
    report = relink(
        pages,
        auto_threshold=args.threshold,
        suggest_threshold=args.suggest_threshold,
        changed_pages=args.changed,
        dry_run=args.dry_run,
    )

    print(f"\nResults {'(dry run)' if args.dry_run else ''}:")
    print(f"  Auto-link candidates: {len(report.auto_candidates)}")
    for src, tgt, score in report.auto_candidates[:10]:
        print(f"    {pages[src].title} → {pages[tgt].title} ({score:.3f})")
    print(f"  Suggested: {len(report.suggested)}")
    for src, tgt, score in report.suggested[:10]:
        print(f"    {pages[src].title} → {pages[tgt].title} ({score:.3f})")
    print(f"  Orphan candidates: {len(report.orphan_candidates)}")
    for hub, orphan, score in report.orphan_candidates[:10]:
        print(f"    {pages[hub].title} → {pages[orphan].title} ({score:.3f})")
    print(f"  Bridge gaps: {len(report.bridge_gaps)}")
    for d1, d2, count in report.bridge_gaps[:10]:
        print(f"    {d1} ↔ {d2} ({count} cross-links)")


if __name__ == "__main__":
    main()
