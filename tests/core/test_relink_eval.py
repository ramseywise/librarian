"""The relinker evaluation on a small synthetic wiki with a hand-set cosine matrix."""

from __future__ import annotations

from pathlib import Path

import pytest

np = pytest.importorskip("numpy", reason="the relinker needs the `api` extra")

import librarian.wiki.relinker as relinker  # noqa: E402
from librarian.wiki.relink_eval import evaluate_relinker, typed_see_also_links  # noqa: E402
from librarian.wiki.relinker import PageInfo, build_link_graph  # noqa: E402

# a -> b (typed), a -> c (typed), d -> e (typed), f isolated. Cosines: a~b high, a~c mid,
# a~f decoy above c, d~e high.
STEMS = ["a", "b", "c", "d", "e", "f"]


def _wiki(tmp_path: Path) -> Path:
    wiki = tmp_path / "wiki"
    (wiki / "rag").mkdir(parents=True)
    links = {
        "a": "- [[B]] — extends\n- [[C]] — related\n",
        "b": "",
        "c": "",
        "d": "- [[E]] — prerequisite-for\n",
        "e": "",
        "f": "- [[A]]\n",  # untyped: never held out, but it does link f and a
    }
    for stem in STEMS:
        (wiki / "rag" / f"{stem}.md").write_text(
            f"---\ntitle: {stem.upper()}\ntags: [rag, concept]\n---\n\n# {stem.upper()}\n\n"
            f"Body [[Z]] stays out of See Also.\n\n## See Also\n{links[stem]}"
        )
    return wiki


def _sim() -> np.ndarray:
    sim = np.full((6, 6), 0.1)
    for i, j, v in [(0, 1, 0.9), (0, 2, 0.7), (3, 4, 0.9), (0, 5, 0.6), (2, 5, 0.6)]:
        sim[i, j] = sim[j, i] = v
    np.fill_diagonal(sim, 1.0)
    return sim


@pytest.fixture
def pages(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, PageInfo]:
    wiki = _wiki(tmp_path)
    monkeypatch.setattr(relinker, "WIKI_DIR", wiki)
    loaded = relinker.load_pages()
    build_link_graph(loaded)
    return loaded


def test_typed_links_come_only_from_see_also(pages: dict[str, PageInfo]) -> None:
    assert typed_see_also_links(pages) == [("a", "b"), ("a", "c"), ("d", "e")]


def test_holding_everything_out_measures_recall_and_leaves_the_graph_alone(
    pages: dict[str, PageInfo],
) -> None:
    before = {s: (set(p.outgoing_links), set(p.incoming_links)) for s, p in pages.items()}
    ids = {s: i for i, s in enumerate(STEMS)}
    result = evaluate_relinker(pages, _sim(), ids, k=2, holdout=1.0, seed=0, domain_tags={"rag"})
    assert (result.typed_links, result.held_out, result.queried_pages) == (3, 3, 2)
    # a's top-2 are b and c (f is linked to a, so skipped) and d's is e: all three come back.
    assert (result.hits, result.recall_at_k) == (3, 1.0)
    assert result.precision_at_k == pytest.approx(3 / (2 * 2))
    assert result.reachable_rate == 1.0
    assert 0 < result.random_recall_at_k < 1
    assert before == {s: (set(p.outgoing_links), set(p.incoming_links)) for s, p in pages.items()}


def test_k_one_misses_the_second_link(pages: dict[str, PageInfo]) -> None:
    ids = {s: i for i, s in enumerate(STEMS)}
    result = evaluate_relinker(pages, _sim(), ids, k=1, holdout=1.0, domain_tags={"rag"})
    assert (result.hits, result.held_out) == (2, 3)  # a→b and d→e; a→c ranked second


def test_unreachable_pairs_are_counted_apart_from_ranking_misses(
    pages: dict[str, PageInfo],
) -> None:
    sim = _sim()
    sim[3, 4] = sim[4, 3] = 0.0  # d~e below the cosine floor
    ids = {s: i for i, s in enumerate(STEMS)}
    result = evaluate_relinker(pages, sim, ids, k=2, holdout=1.0, domain_tags={"rag"})
    assert result.hits == 2 and result.reachable == 2


def test_seed_makes_the_sample_repeatable(pages: dict[str, PageInfo]) -> None:
    ids = {s: i for i, s in enumerate(STEMS)}
    first = evaluate_relinker(pages, _sim(), ids, holdout=0.34, seed=3, domain_tags={"rag"})
    again = evaluate_relinker(pages, _sim(), ids, holdout=0.34, seed=3, domain_tags={"rag"})
    assert first == again and first.held_out == 1


def test_no_typed_links_is_a_zero_result_not_an_error(pages: dict[str, PageInfo]) -> None:
    result = evaluate_relinker(pages, _sim(), {}, domain_tags={"rag"})
    assert (result.held_out, result.recall_at_k, result.precision_at_k) == (0, 0.0, 0.0)
