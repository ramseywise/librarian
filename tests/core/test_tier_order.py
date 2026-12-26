"""Tier inversions between wiki prerequisite links and course tiers (courses/checks/tier_order.py)."""

from __future__ import annotations

from pathlib import Path

from librarian.courses.checks.tier_order import inversions
from librarian.wiki.pages import PageLinks, _public_pages


def _page(wiki: Path, rel: str, see_also: str = "") -> None:
    path = wiki / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    title = path.stem.replace("-", " ").title()
    path.write_text(
        f"---\ntitle: {title}\ntags: [rag, concept]\n---\n\n# {title}\n\n## See Also\n{see_also}\n"
    )


def test_prerequisite_tiered_above_its_page_is_an_inversion(tmp_path: Path) -> None:
    _page(
        tmp_path,
        "rag/basics.md",
        "- [[Advanced]] — prerequisite-for\n- [[Middle]] — prerequisite-for",
    )
    _page(tmp_path, "rag/advanced.md")
    _page(tmp_path, "rag/middle.md")
    _page(tmp_path, "rag/untiered.md", "- [[Advanced]] — prerequisite-for")
    pages = _public_pages(tmp_path)
    places = {
        "basics": {"tier": "foundations"},
        "advanced": {"tier": "specialist"},
        "middle": {"tier": "foundations"},
        "untiered": {"modules": ["ai/rag"]},
    }
    assert inversions(places, pages, PageLinks(pages)) == [
        "rag/advanced.md (specialist) is a prerequisite for rag/basics.md (foundations)"
    ]


def test_tiers_ignore_embedding_neighbours() -> None:
    """A note's tier reaches only pages it links itself: the embedding merge runs on some
    machines and not others (no `api` extra in CI), so the check must not depend on it."""
    from librarian.courses.curriculum import _build, placements, without_semantic
    from librarian.courses.loader import Catalog, LessonRec, WikiRef

    def lesson(stem: str, tier: str, concepts: list[str], semantic: int) -> LessonRec:
        return LessonRec(
            id=f"ai/01-mod/notes/{stem}", course="ai", module="01-mod", title=stem,
            summary="", order=0, section="Notes", kind="reading", source="", body="",
            concepts=concepts, semantic=semantic, tier=tier,
        )  # fmt: skip

    wiki = {pid: WikiRef(id=pid, title=pid, summary="", domain="rag") for pid in ("a", "b")}
    intro = lesson("01-intro", "foundations", ["a", "b"], semantic=1)  # b only by embedding
    deep = lesson("02-deep", "specialist", ["b"], semantic=0)
    cat = Catalog(
        courses=[{"id": "ai", "title": "AI", "modules": [{"id": "01-mod", "title": "Mod",
                  "lessons": [{"id": intro.id}, {"id": deep.id}]}]}],
        lessons={intro.id: intro, deep.id: deep}, wiki=wiki, by_concept={},
    )  # fmt: skip
    assert placements(_build(cat, []))["b"]["tier"] == "foundations"
    linked = placements(_build(without_semantic(cat), []))
    assert (linked["a"]["tier"], linked["b"]["tier"]) == ("foundations", "specialist")
    assert intro.concepts == ["a", "b"]  # the catalog itself is left alone
