"""Query-form labels for golden entries (issue #304) and the paraphrase overlap check.

Forms:
- own-words: a question someone would ask in their own words without having seen the page.
- paraphrase: a restatement of a sentence or claim on the page in different words.
- identifier: a query built on an exact name, symbol or term the page uses.
"""

from __future__ import annotations

import re
from pathlib import Path

FORMS: tuple[str, ...] = ("own-words", "paraphrase", "identifier")

# Provisional: 2 is the value the reference project uses. Tune it once the owner's labels
# exist (issue #304).
MAX_SHARED_TERMS = 2

REPO_ROOT = Path(__file__).resolve().parents[1]

_STOPWORDS = frozenset(
    [
        "the",
        "and",
        "for",
        "with",
        "that",
        "this",
        "from",
        "are",
        "was",
        "were",
        "has",
        "have",
        "had",
        "not",
        "but",
        "can",
        "how",
        "what",
        "why",
        "when",
        "which",
        "who",
        "does",
        "did",
        "you",
        "your",
        "its",
        "into",
        "than",
        "then",
        "them",
        "they",
        "their",
        "there",
        "these",
        "those",
        "about",
        "over",
        "under",
        "between",
        "should",
        "would",
        "could",
        "will",
        "use",
        "using",
        "used",
        "any",
        "all",
        "out",
        "one",
    ]
)


def distinctive_terms(text: str) -> set[str]:
    """Lowercased `[a-z0-9]+` word tokens, minus a small stopword list and tokens under 3 chars."""
    return {
        t for t in re.findall(r"[a-z0-9]+", text.lower()) if len(t) >= 3 and t not in _STOPWORDS
    }


def page_title_text(page: Path) -> str:
    """The frontmatter `title:` plus the first `#` heading of a wiki page (missing file: "")."""
    return " ".join(page_title_parts(page))


def page_title_parts(page: Path) -> tuple[str, str]:
    """(frontmatter title, first `#` heading) of a wiki page; empty strings if absent."""
    if not page.is_file():
        return "", ""
    title = heading = ""
    in_front = False
    for i, line in enumerate(page.read_text(encoding="utf-8").splitlines()):
        if i == 0 and line.strip() == "---":
            in_front = True
            continue
        if in_front:
            if line.strip() == "---":
                in_front = False
            elif line.startswith("title:") and not title:
                title = line.split(":", 1)[1].strip().strip("\"'")
            continue
        if line.startswith("# "):
            heading = line[2:].strip()
            break
    return title, heading


def shared_terms(query: str, page: Path) -> set[str]:
    """Distinctive terms of `query` also in the page's title and first heading."""
    return distinctive_terms(query) & distinctive_terms(page_title_text(page))


def overlap_violations(
    entries: list[dict], root: Path = REPO_ROOT, max_shared: int = MAX_SHARED_TERMS
) -> tuple[int, list[str]]:
    """Check paraphrase-labelled raw golden entries (dicts).

    Returns (number checked, violation messages). A paraphrase entry violates when its query
    shares more than `max_shared` distinctive terms with the title or first heading of any of
    its `source_pages` (repo-relative paths under `root`). Other forms are not checked.
    """
    checked = 0
    problems: list[str] = []
    for e in entries:
        if e.get("form") != "paraphrase":
            continue
        checked += 1
        for sp in e.get("source_pages", []):
            shared = shared_terms(e["query"], root / sp)
            if len(shared) > max_shared:
                problems.append(f"{e['id']}: shares {sorted(shared)} with {sp}")
    return checked, problems
