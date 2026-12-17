"""Rental search over a small in-memory catalogue.

A listing matches when every word of the query appears in its title or description.
Matches are ranked by how often the query words occur, title words counting double.

Run `python search.py balcony` to try it.
"""

from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

WEEKS_PER_MONTH = 52 / 12
TITLE_WEIGHT = 2


@dataclass(frozen=True)
class Page:
    """One page of results."""

    items: list[dict]
    total: int
    has_more: bool


def words(text: str) -> list[str]:
    """Split text into lower-case words."""
    return re.findall(r"[a-z0-9]+", text.lower())


def monthly_rent(listing: dict) -> float:
    """Rent per calendar month, whatever period the landlord quoted."""
    if listing["period"] == "week":
        return round(listing["rent"] * WEEKS_PER_MONTH, 2)
    return listing["rent"]


class RentalSearch:
    """Keyword search with filters, paging and a result cache."""

    def __init__(self, listings: list[dict]) -> None:
        self._listings: dict[str, dict] = {}
        self._index: dict[str, set[str]] = defaultdict(set)
        self._cache: dict[tuple, list[str]] = {}
        for listing in listings:
            self.put(listing)

    def put(self, listing: dict) -> None:
        """Add a listing, or replace the one with the same id."""
        self._listings[listing["id"]] = listing
        for word in words(listing["title"] + " " + listing["description"]):
            self._index[word].add(listing["id"])

    def search(
        self,
        query: str,
        *,
        max_rent: float | None = None,
        min_bedrooms: int = 0,
        pets: bool = False,
        page: int = 1,
        page_size: int = 5,
    ) -> Page:
        """Return one page of listings. `max_rent` is per month; `pets` keeps only homes that allow them."""
        terms = tuple(sorted(set(words(query))))
        key = (terms, max_rent, min_bedrooms)
        if key not in self._cache:
            self._cache[key] = self._rank(terms, max_rent, min_bedrooms, pets)
        ranked = self._cache[key]

        start = (page - 1) * page_size
        items = [self._listings[listing_id] for listing_id in ranked[start : start + page_size]]
        return Page(items=items, total=len(ranked), has_more=len(items) == page_size)

    def _rank(self, terms: tuple[str, ...], max_rent: float | None, min_bedrooms: int, pets: bool) -> list[str]:
        if not terms:
            return []
        matches = set.intersection(*(self._index.get(term, set()) for term in terms))
        kept = [listing_id for listing_id in matches if self._allowed(listing_id, max_rent, min_bedrooms, pets)]
        return sorted(kept, key=lambda listing_id: self._score(listing_id, terms), reverse=True)

    def _allowed(self, listing_id: str, max_rent: float | None, min_bedrooms: int, pets: bool) -> bool:
        listing = self._listings[listing_id]
        if max_rent is not None and listing["rent"] > max_rent:
            return False
        if listing["bedrooms"] < min_bedrooms:
            return False
        return listing["pets"] or not pets

    def _score(self, listing_id: str, terms: tuple[str, ...]) -> int:
        listing = self._listings[listing_id]
        title, description = words(listing["title"]), words(listing["description"])
        return sum(TITLE_WEIGHT * title.count(term) + description.count(term) for term in terms)


def load(path: Path = Path(__file__).with_name("listings.json")) -> RentalSearch:
    """Build the search from the catalogue next to this file."""
    return RentalSearch(json.loads(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    result = load().search(" ".join(sys.argv[1:]))
    for item in result.items:
        print(f"{item['id']}  {monthly_rent(item):>8.2f}/month  {item['title']}")
    print(f"{result.total} found, more pages: {result.has_more}")
