"""Offline quality check for the relinker: can it re-suggest links a human already wrote?

    uv run librarian wiki relink-eval [--k 5] [--holdout 0.2] [--seed 0] [--json]

Takes the typed `## See Also` links on public pages (`- [[X]] — extends`), holds a seeded sample
of them out of an in-memory copy of the link graph (every link between the two pages goes, in
both directions, because the relinker skips a pair linked either way) and asks the relinker's own
ranker (`relinker.rank_candidates`) for each source page's top-k. Nothing is written: no wiki
page, no suggestion file. Pages under `private/` are never loaded, so no output can name one.

- recall@k: held-out links whose target is in the source page's top-k, over all held-out links.
- precision@k (a proxy): hits over k times the number of pages queried. Only held-out links are
  known positives, so every other suggestion counts as a miss and the figure is a lower bound.
- reachable: held-out links whose pair clears the ranker's cosine floor at all. A miss below it
  is an embedding failure, a miss above it is a scoring one.
- random recall@k: what picking k unlinked pages at random would score, for scale.

No paid API: the cosine matrix comes from the local embedding model in settings.
"""

from __future__ import annotations

import argparse
import json
import random
import re
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, Any

from librarian.log_config import get_logger
from librarian.wiki.common import TYPED_LINK_RE, LinkEntry, LinkIndex, resolve_link
from librarian.wiki.relinker import PageInfo, _domain_tag_set, rank_candidates

if TYPE_CHECKING:
    import numpy as np
    from numpy.typing import NDArray

log = get_logger(__name__)

_SEE_ALSO_RE = re.compile(r"^##\s+See Also\s*$", re.IGNORECASE | re.MULTILINE)
_NEXT_HEADING_RE = re.compile(r"^#{1,2}\s", re.MULTILINE)


@dataclass(frozen=True)
class RelinkEvalResult:
    k: int
    holdout: float
    seed: int
    suggest_threshold: float
    pages: int
    typed_links: int
    held_out: int
    queried_pages: int
    hits: int
    reachable: int
    recall_at_k: float
    precision_at_k: float
    reachable_rate: float
    random_recall_at_k: float


def typed_see_also_links(pages: dict[str, PageInfo]) -> list[tuple[str, str]]:
    """(source stem, target stem) for each typed link in a `## See Also` section, sorted, unique."""
    index = LinkIndex(
        LinkEntry(
            key=stem,
            path=str(info.path.name),
            stem=stem,
            title=info.title,
            aliases=tuple(info.aliases),
        )
        for stem, info in pages.items()
    )
    found: set[tuple[str, str]] = set()
    for stem, info in pages.items():
        text = info.path.read_text(errors="replace")
        start = _SEE_ALSO_RE.search(text)
        if start is None:
            continue
        rest = text[start.end() :]
        end = _NEXT_HEADING_RE.search(rest)
        section = rest[: end.start()] if end else rest
        for line in section.splitlines():
            match = TYPED_LINK_RE.match(line.strip())
            if match is None:
                continue
            target = resolve_link(match.group(1), index)
            if target is not None and target != stem:
                found.add((stem, target))
    return sorted(found)


def _without_pairs(pages: dict[str, PageInfo], pairs: set[tuple[str, str]]) -> dict[str, PageInfo]:
    """A copy of the graph with each pair unlinked in both directions; the input is untouched."""
    copy = {
        stem: PageInfo(
            info.path,
            info.stem,
            info.title,
            info.tags,
            info.domain,
            info.type_tag,
            info.aliases,
            set(info.outgoing_links),
            set(info.incoming_links),
        )
        for stem, info in pages.items()
    }
    for a, b in pairs:
        copy[a].outgoing_links.discard(b)
        copy[a].incoming_links.discard(b)
        copy[b].outgoing_links.discard(a)
        copy[b].incoming_links.discard(a)
    return copy


def evaluate_relinker(
    pages: dict[str, PageInfo],
    sim: NDArray[np.floating[Any]],
    id_to_idx: dict[str, int],
    *,
    k: int = 5,
    holdout: float = 0.2,
    seed: int = 0,
    suggest_threshold: float = 0.55,
    domain_tags: set[str] | None = None,
) -> RelinkEvalResult:
    """Hold out a share of the typed See Also links and measure how many the ranker returns.

    `pages` must already have its link graph built (`relinker.build_link_graph`); `sim` is the
    cosine matrix indexed by `id_to_idx`. Pure: reads page text, writes nothing.
    """
    domain_tags = _domain_tag_set() if domain_tags is None else domain_tags
    links = [(a, b) for a, b in typed_see_also_links(pages) if a in id_to_idx and b in id_to_idx]
    count = round(len(links) * holdout) if links else 0
    held = random.Random(seed).sample(links, count) if count else []
    graph = _without_pairs(pages, set(held))
    by_source: dict[str, set[str]] = {}
    for a, b in held:
        by_source.setdefault(a, set()).add(b)

    floor = suggest_threshold - 0.15
    hits = reachable = 0
    random_expected = 0.0
    for source, targets in sorted(by_source.items()):
        top = {
            s
            for s, _ in rank_candidates(
                source, graph, sim, id_to_idx, domain_tags, suggest_threshold, k
            )
        }
        hits += len(targets & top)
        pool = sum(
            1
            for other in id_to_idx
            if other != source
            and other in graph
            and other not in graph[source].outgoing_links | graph[source].incoming_links
        )
        for target in targets:
            reachable += float(sim[id_to_idx[source], id_to_idx[target]]) >= floor
            random_expected += min(1.0, k / pool) if pool else 0.0
    n = len(held)
    queried = len(by_source)
    return RelinkEvalResult(
        k=k,
        holdout=holdout,
        seed=seed,
        suggest_threshold=suggest_threshold,
        pages=len(pages),
        typed_links=len(links),
        held_out=n,
        queried_pages=queried,
        hits=hits,
        reachable=reachable,
        recall_at_k=hits / n if n else 0.0,
        precision_at_k=hits / (queried * k) if queried else 0.0,
        reachable_rate=reachable / n if n else 0.0,
        random_recall_at_k=random_expected / n if n else 0.0,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--holdout", type=float, default=0.2, help="share of typed links held out")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--suggest-threshold", type=float, default=0.55)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    from librarian.config import get_settings
    from librarian.wiki.relinker import build_link_graph, load_pages, load_similarity

    pages = load_pages()
    build_link_graph(pages)
    sim, id_to_idx = load_similarity()
    if not id_to_idx:
        print("relink-eval: no embeddings; nothing to evaluate")
        return 1
    result = evaluate_relinker(
        pages,
        sim,
        id_to_idx,
        k=args.k,
        holdout=args.holdout,
        seed=args.seed,
        suggest_threshold=args.suggest_threshold,
    )
    log.info("relink_eval.done", **asdict(result))
    model = get_settings().embedding_model
    if args.json:
        print(json.dumps({"embedding_model": model, **asdict(result)}, indent=2))
        return 0
    print(f"embedding model: {model}")
    print(
        f"public pages {result.pages}, typed See Also links {result.typed_links}, "
        f"held out {result.held_out} (holdout {result.holdout}, seed {result.seed}), "
        f"{result.queried_pages} source pages queried"
    )
    print(
        f"recall@{result.k} {result.recall_at_k:.3f} ({result.hits}/{result.held_out}), "
        f"precision@{result.k} (proxy, lower bound) {result.precision_at_k:.3f}, "
        f"reachable {result.reachable_rate:.3f}, random recall@{result.k} "
        f"{result.random_recall_at_k:.3f}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
