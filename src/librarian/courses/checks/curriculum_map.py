#!/usr/bin/env python3
"""Build the curriculum map: every lesson, how it connects, and where the connections have broken.

The map is generated from data/courses/ on every run, so it cannot drift from the lessons. It answers the
structural questions; the curriculum-steward agent answers the ones that need reading. It reads paths and links,
which `librarian.courses.curriculum` (the wiki-page facet of the graph UI's filter panel) does not, so the two
share no code. Private lessons (data/courses/private/) are never read.

    librarian courses check curriculum build                write the JSON map, print a summary
    librarian courses check curriculum issues [--pillar P] [--kind K] [--strict]
    librarian courses check curriculum find "positional encoding"   where a topic already lives
    librarian courses check curriculum note <path>          one lesson's neighbours

The JSON goes to .cache/curriculum-map.json (gitignored), or --out. A "pillar" here is a course/module folder.

Issue kinds, most actionable first:
    missing_next_target  a lesson's ## Next links to a file that does not exist
    next_out_of_order    a lesson's ## Next skips or misses the following lesson in its module
    not_in_readme        the module readme never links to this lesson
    deck_stale_source    a deck slide's source: names a lesson that does not exist
    deck_gap             the module has a deck, and no slide cites this lesson
    ledger_stale_note    a reading-ledger row maps a reading to a lesson that does not exist
    duplicate_number     two lessons in a module share a number
    number_gap           a module's lesson numbers skip a value
    no_inbound           no other lesson links here (information: a first lesson often has none)
    concept_unlinked     the lesson uses a maths concept from data/concept_homes.json and links none of its
                         homes (information: passing mentions are fine, a first use that needs the idea is not)
    no_cross_links       the module readme has neither a Builds on nor a Feeds into table
    no_unit_at_depth     a module with tagged lessons has nothing at intro, core or deep (information: until
                         the tagging is done; `librarian.courses.depth`). An untagged module raises none.
    no_tier              a lesson has no tier in a module where another lesson has one (information)
    depth_order          a tagged lesson's sections step back down in depth, so it is not yet written
                         intro, then core, then deep (information: the lesson's rebuild list)
    tier_inversion       a lesson `requires` a lesson at a higher tier, so the background comes after the
                         lesson that needs it (information while tiers are set by hand)
"""

from __future__ import annotations

import argparse
import contextlib
import itertools
import json
import math
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Sequence
from pathlib import Path
from urllib.parse import unquote

import yaml

from librarian.config import get_settings
from librarian.courses.checks.common import default_root, split_front
from librarian.courses.depth import (
    DEPTHS,
    TIERS,
    covered,
    depth_of,
    order_breaks,
    sections_of,
    tier_of,
)

SUBJECTS = (
    "programming",
    "data-analytics",
    "data-engineering",
    "data-science",
    "generative-ai",
    "ai-engineering",
    "nonprofit",
)
SKIP_PARTS = {"practice", "sources", "slides", "checkpoints", "__pycache__", ".ipynb_checkpoints"}
INFO_KINDS = {
    "no_inbound",
    "concept_unlinked",
    "no_unit_at_depth",
    "no_tier",
    "depth_order",
    "tier_inversion",
}

FENCE = re.compile(r"^```.*?^```", re.S | re.M)
LINK = re.compile(r"\[[^\]]*\]\(([^)\s#]+)(?:#[^)]*)?\)")
H1 = re.compile(r"^# +(.+)$", re.M)
H2 = re.compile(r"^## +(.+)$", re.M)
LEVELED = re.compile(r"^(##+) +(.+?)\s*$", re.M)  # every heading below the title, with its level
NEXT = re.compile(r"^## +Next\b[^\n]*\n(.*?)(?=^## |\Z)", re.S | re.M)
NUMBER = re.compile(r"^(\d+)([a-z]?)[-_.]")  # 13b is a deliberate second note beside 13
CROSS = re.compile(r"^(?:#+ +|\*\*)(?:Builds on|Feeds into)\b", re.M | re.I)
DECK_SOURCE = re.compile(
    r"""\bsource:\s*["']?([^"'\s#,}]+\.md)"""
)  # block or inline {source: x, ...}
WORD = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
STOPWORDS = {
    "a",
    "an",
    "in",
    "of",
    "on",
    "to",
    "the",
    "and",
    "for",
    "with",
    "from",
    "into",
    "that",
    "this",
    "what",
    "how",
    "why",
    "are",
}


def front_value(front: str, key: str) -> str | None:
    match = re.search(rf"^{key}:\s*(.+?)\s*(?:#.*)?$", front, re.M)
    return match.group(1).strip("\"'") if match else None


def classification(front: str, prose: str) -> dict:
    """A lesson's tier and depth from its frontmatter: `tier`, `depth` (the default for its
    sections), `depths` (every depth it has something at) and `depth_order` (the sections that step
    back down), plus `requires` (the course-relative paths of the lessons it names as background).
    All empty for a lesson that carries none of these fields."""
    empty = {"tier": "", "depth": "", "depths": [], "depth_order": [], "requires": []}
    if "depth" not in front and "tier" not in front and "requires" not in front:
        return empty
    try:
        meta = yaml.safe_load(front)
    except yaml.YAMLError:
        return empty
    if not isinstance(meta, dict):
        return empty
    own = depth_of(meta.get("depth"))
    sections = sections_of(meta.get("depth_sections"))
    found = covered(own, sections)
    headings = [(len(marks), text) for marks, text in LEVELED.findall(prose)]
    requires = meta.get("requires")
    return {
        "tier": tier_of(meta.get("tier")),
        "depth": own,
        "depths": [d for d in DEPTHS if d in found],
        "depth_order": order_breaks(own, sections, headings),
        "requires": [str(r) for r in requires] if isinstance(requires, list) else [],
    }


def links_in_order(text: str, source: Path, root: Path) -> list[str]:
    """Repo-relative paths of the local files a markdown text links to, as written, code fences excluded."""
    found = []
    for target in LINK.findall(FENCE.sub("", text)):
        if "://" in target or target.startswith(("/", "mailto:")):
            continue
        resolved = (source.parent / unquote(target)).resolve()
        # a link that climbs out of the root is link_check's concern
        with contextlib.suppress(ValueError):
            found.append(resolved.relative_to(root).as_posix())
    return found


def links_from(text: str, source: Path, root: Path) -> set[str]:
    """Repo-relative paths of the local files a markdown text links to, code fences excluded."""
    return set(links_in_order(text, source, root))


def find_notes(root: Path) -> list[Path]:
    notes = []
    for subject in SUBJECTS:
        for path in sorted((root / subject).rglob("*.md")) if (root / subject).is_dir() else []:
            parts = path.relative_to(root).parts
            if path.parent.name == "notes" and not SKIP_PARTS.intersection(parts):
                notes.append(path)
    return notes


def read_note(path: Path, root: Path) -> dict:
    front, body = split_front(path.read_text(encoding="utf-8"))
    prose = FENCE.sub("", body)
    title = H1.search(prose)
    next_section = NEXT.search(prose)
    number = NUMBER.match(path.name)
    return {
        "path": path.relative_to(root).as_posix(),
        "pillar": path.parent.parent.relative_to(root).as_posix(),
        "subject": path.relative_to(root).parts[0],
        "number": int(number.group(1)) if number else None,
        "suffix": number.group(2) if number else "",
        "title": title.group(1).strip() if title else path.stem,
        "words": len(body.split()),
        "status": front_value(front, "status"),
        "origin": front_value(front, "origin"),
        "confidence": front_value(front, "confidence"),
        **classification(front, prose),
        "headings": [h.strip() for h in H2.findall(prose)],
        "links": sorted(links_from(body, path, root)),
        "next": sorted(links_from(next_section.group(1), path, root)) if next_section else None,
        "inbound": [],
    }


def _readme(folder: Path) -> Path:
    """The folder's readme: `readme.md` or `README.md`."""
    for name in ("readme.md", "README.md"):
        if (folder / name).is_file():
            return (folder / name).resolve()
    return (folder / "readme.md").resolve()


def build(root: Path, ledger: Path | None = None, concepts: Path | None = None) -> dict:
    root = root.resolve()
    notes = {}
    for path in find_notes(root):
        note = read_note(path, root)
        notes[note["path"]] = note

    pillars: dict[str, dict] = {}
    for note in notes.values():
        pillars.setdefault(
            note["pillar"], {"path": note["pillar"], "subject": note["subject"], "notes": []}
        )
        pillars[note["pillar"]]["notes"].append(note["path"])
        for target in note["links"]:
            if target in notes and target != note["path"]:
                notes[target]["inbound"].append(note["path"])

    issues: list[dict] = []

    def add(kind: str, path: str, detail: str) -> None:
        pillar = next(
            (
                p
                for p in sorted(pillars, key=len, reverse=True)
                if path == p or path.startswith(p + "/")
            ),
            None,
        )
        issues.append({"kind": kind, "path": path, "pillar": pillar, "detail": detail})

    for name, pillar in sorted(pillars.items()):
        members = sorted(pillar["notes"])
        # A programming module is listed by its track's README, one level up, and has no chapter tables.
        exempt = pillar["subject"] == "programming"
        readme = _readme(root / name)
        if exempt and not readme.is_file():
            readme = _readme(root / name / "..")
        readme_links: set[str] = set()
        readme_order: list[str] = []
        if readme.is_file():
            readme_text = readme.read_text(encoding="utf-8")
            readme_order = [t for t in links_in_order(readme_text, readme, root) if t in members]
            readme_links = links_from(readme_text, readme, root)
            pillar["has_cross_links"] = bool(CROSS.search(FENCE.sub("", readme_text)))
            if not pillar["has_cross_links"] and not exempt:
                add("no_cross_links", f"{name}/{readme.name}", "no Builds on or Feeds into table")
        else:
            pillar["has_cross_links"] = False
            add("no_cross_links", f"{name}/{readme.name}", "the pillar has no README")

        for path in members:
            if readme.is_file() and path not in readme_links:
                add(
                    "not_in_readme",
                    path,
                    f"{readme.resolve().relative_to(root).as_posix()} does not link to it",
                )

        labels = [
            (notes[p]["number"], notes[p]["suffix"])
            for p in members
            if notes[p]["number"] is not None
        ]
        for (number, suffix), count in sorted(Counter(labels).items()):
            if count > 1:
                add(
                    "duplicate_number",
                    name,
                    f"note number {number:02d}{suffix} is used {count} times",
                )
        numbers = sorted({number for number, _ in labels})
        for low, high in itertools.pairwise(numbers):
            if high - low > 1:
                span = f"{low + 1:02d}" if high - low == 2 else f"{low + 1:02d} to {high - 1:02d}"
                add("number_gap", name, f"no note numbered {span}")

        ordered = sorted(
            (p for p in members if notes[p]["number"] is not None),
            key=lambda p: (notes[p]["number"], notes[p]["suffix"], p),
        )
        for index, path in enumerate(ordered):
            targets = notes[path]["next"]
            if targets is None:
                continue
            for target in targets:
                if not (root / target).exists():
                    add(
                        "missing_next_target",
                        path,
                        f"## Next links to {target}, which does not exist",
                    )
            if index + 1 < len(ordered) and ordered[index + 1] not in targets:
                # The readme sets the reading order: a note may follow it rather than the numbers.
                follows_readme = any(
                    a == path and b in targets for a, b in itertools.pairwise(readme_order)
                )
                # A note the readme reads last may close the pillar, pointing only outside it.
                closes_pillar = (
                    bool(readme_order)
                    and list(dict.fromkeys(readme_order))[-1] == path
                    and not any(t.startswith(f"{name}/") for t in targets)
                )
                if not follows_readme and not closes_pillar:
                    add("next_out_of_order", path, f"## Next does not link to {ordered[index + 1]}")

        tagged = [p for p in members if notes[p]["depths"]]
        pillar["depths"] = {d: sum(d in notes[p]["depths"] for p in members) for d in DEPTHS}
        pillar["untagged"] = len(members) - len(tagged)
        for depth in DEPTHS if tagged else ():
            if not pillar["depths"][depth]:
                add("no_unit_at_depth", name, f"no lesson or section at {depth}")
        pillar["tiers"] = {t: sum(notes[p]["tier"] == t for p in members) for t in TIERS}
        for path in members:
            if any(pillar["tiers"].values()) and not notes[path]["tier"]:
                add("no_tier", path, "no tier, and another lesson of the module has one")
            if notes[path]["depth_order"]:
                add(
                    "depth_order", path, "steps back down: " + "; ".join(notes[path]["depth_order"])
                )
            for needed in notes[path]["requires"]:
                own, before = notes[path]["tier"], notes.get(needed, {}).get("tier", "")
                if own and before and TIERS.index(before) > TIERS.index(own):
                    add("tier_inversion", path, f"{own}, and requires {needed} ({before})")

        deck = root / name / "slides" / "deck.yaml"
        pillar["has_deck"] = deck.is_file()
        if deck.is_file():
            cited = set()
            for source in DECK_SOURCE.findall(deck.read_text(encoding="utf-8")):
                resolved = (root / name / source).resolve()
                if not resolved.exists():
                    add(
                        "deck_stale_source",
                        f"{name}/slides/deck.yaml",
                        f"source: {source} does not exist",
                    )
                else:
                    cited.add(resolved.relative_to(root).as_posix())
            for path in members:
                if path not in cited:
                    add("deck_gap", path, f"no slide in {name}/slides/deck.yaml cites it")

    if ledger is not None and ledger.is_file():
        stale = Counter()
        for line in ledger.read_text(encoding="utf-8").splitlines():
            if line.strip():
                note = json.loads(line).get("note")
                if note and not (root / note).exists():
                    stale[note] += 1
        for note, count in sorted(stale.items()):
            add(
                "ledger_stale_note",
                note,
                f"{count} ledger row(s) map a reading to this missing note",
            )

    for note in notes.values():
        note["inbound"] = sorted(note["inbound"])
        if not note["inbound"]:
            add("no_inbound", note["path"], "no other note links here")

    if concepts is not None:
        for path, detail in unlinked_concepts(notes, root, concepts):
            add("concept_unlinked", path, detail)

    return {"notes": notes, "pillars": pillars, "issues": issues}


def unlinked_concepts(notes: dict, root: Path, registry: Path) -> list[tuple[str, str]]:
    """(lesson, detail) for each lesson that uses a registered concept and links none of its homes."""
    if not registry.is_file():
        return []
    concepts = json.loads(registry.read_text(encoding="utf-8"))["concepts"]
    found = []
    for path, note in sorted(notes.items()):
        text = (root / path).read_text(encoding="utf-8")
        _, body = split_front(text)
        prose = FENCE.sub(lambda m: "\n" * m.group(0).count("\n"), body)  # keep line numbers
        offset = text.count("\n") - body.count("\n")
        for name, concept in concepts.items():
            homes = [h.split("#")[0] for h in concept["homes"]]
            if path in homes or set(note["links"]) & set(homes):
                continue
            match = re.search(concept["pattern"], prose, re.I)
            if match:
                line = offset + prose.count("\n", 0, match.start()) + 1
                found.append(
                    (
                        path,
                        f"uses {name} ('{match.group(0)}', line {line}) "
                        f"with no link to {concept['homes'][0]}",
                    )
                )
    return found


def tokens(text: str) -> set[str]:
    return {w for w in WORD.findall(text.lower()) if w not in STOPWORDS}


def find_topic(curriculum: dict, query: str, root: Path, limit: int = 10) -> list[dict]:
    """Rank notes for a topic. Rare words count for more, and the exact phrase counts most."""
    wanted = tokens(query)
    phrase = " ".join(query.lower().split())
    multiword = len(wanted) > 1
    documents = {}
    frequency = Counter()
    for note in curriculum["notes"].values():
        body = (root / note["path"]).read_text(encoding="utf-8").lower()
        documents[note["path"]] = (body, tokens(body))
        frequency.update(wanted & documents[note["path"]][1])
    total = max(len(documents), 1)
    weight = {w: math.log((1 + total) / (1 + frequency[w])) + 0.1 for w in wanted}

    ranked = []
    for note in curriculum["notes"].values():
        body, body_tokens = documents[note["path"]]
        found = wanted & body_tokens
        if not found:
            continue
        title_tokens = tokens(note["title"])
        heading_tokens = tokens(" ".join(note["headings"]))
        phrase_hits = body.count(phrase) if multiword else 0
        score = sum(
            weight[w] * (1 + 5 * (w in title_tokens) + 3 * (w in heading_tokens)) for w in found
        )
        score += 10 * min(phrase_hits, 5)
        if multiword and len(found) == 1 and not phrase_hits:
            score /= 4  # one word of a phrase, on its own, is weak evidence
        matching = [h for h in note["headings"] if wanted & tokens(h)]
        ranked.append(
            {
                "path": note["path"],
                "score": round(score, 1),
                "title": note["title"],
                "phrase_hits": phrase_hits,
                "headings": matching[:4],
            }
        )
    return sorted(ranked, key=lambda r: (-r["score"], r["path"]))[:limit]


def summary(curriculum: dict) -> str:
    notes = curriculum["notes"].values()
    by_subject = Counter(n["subject"] for n in notes)
    pillar_count = Counter(p["subject"] for p in curriculum["pillars"].values())
    words = defaultdict(int)
    for note in notes:
        words[note["subject"]] += note["words"]
    lines = [f"{'subject':<18}{'pillars':>8}{'notes':>7}{'words':>10}"]
    for subject in SUBJECTS:
        lines.append(
            f"{subject:<18}{pillar_count[subject]:>8}{by_subject[subject]:>7}{words[subject]:>10}"
        )
    lines.append("")
    kinds = Counter(i["kind"] for i in curriculum["issues"])
    lines.extend(
        f"{kinds[k]:>5}  {k}" for k in sorted(kinds, key=lambda k: (k in INFO_KINDS, -kinds[k]))
    )
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="librarian courses check curriculum",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--root", type=Path, default=None, help="courses dir (default: data/courses)"
    )
    parser.add_argument(
        "--ledger",
        type=Path,
        default=None,
        help="reading ledger jsonl (default: the sources repo's, if present)",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=None,
        help="where `build` writes the JSON (default: .cache/curriculum-map.json)",
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build")
    issues_parser = commands.add_parser("issues")
    issues_parser.add_argument(
        "--pillar", help="only this pillar, or every pillar under this prefix"
    )
    issues_parser.add_argument("--kind")
    issues_parser.add_argument(
        "--strict", action="store_true", help="exit 1 on any issue that is not information only"
    )
    find_parser = commands.add_parser("find")
    find_parser.add_argument("query")
    note_parser = commands.add_parser("note")
    note_parser.add_argument("path")
    args = parser.parse_args(argv)

    root = (args.root or default_root()).resolve()
    settings = get_settings()
    ledger = args.ledger or settings.papers_dir / "ledger.jsonl"
    curriculum = build(root, ledger, settings.concept_homes_file)

    if args.command == "build":
        out = args.out or settings.curriculum_map_file
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            json.dumps(curriculum, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(summary(curriculum))
        print(f"\nwrote {out}")
    elif args.command == "issues":
        selected = [
            i
            for i in curriculum["issues"]
            if (not args.kind or i["kind"] == args.kind)
            and (not args.pillar or (i["pillar"] or i["path"]).startswith(args.pillar.rstrip("/")))
        ]
        for issue in selected:
            print(f"{issue['kind']:<20} {issue['path']}: {issue['detail']}")
        actionable = [i for i in selected if i["kind"] not in INFO_KINDS]
        print(f"{len(actionable)} issue(s), {len(selected) - len(actionable)} information only")
        if args.strict and actionable:
            return 1
    elif args.command == "find":
        for row in find_topic(curriculum, args.query, root):
            headings = f"  [{'; '.join(row['headings'])}]" if row["headings"] else ""
            print(f"{row['score']:>6}  {row['path']}  {row['title']}{headings}")
    elif args.command == "note":
        key = Path(args.path).as_posix().removeprefix("./")
        note = curriculum["notes"].get(key)
        if note is None:
            print(f"not a note: {key}", file=sys.stderr)
            return 2
        print(json.dumps(note, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
