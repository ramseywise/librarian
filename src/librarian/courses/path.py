"""A learner's own syllabus: the notes their tier assigns in each placed subject, in course order.

Deterministic and computed on read, never stored: when a note is added or re-tiered the syllabus
follows. Only the placements, the interests and the goal are stored (`librarian.courses.intake`).

Two axes (`librarian.courses.depth`). The **tier** of a note decides whether it is assigned: a
learner on tier T in a subject is assigned the notes at T and below, and the rest are offered,
never locked. The **depth** of a section decides whether it starts open (`OPEN`).

- A unit is a note (a lesson in the module's `notes/`). Modules keep course order, except that the modules the learner's interests name come first.
- A module with nothing assigned shows its nearest note (the lowest tier above the learner's),
  marked `nearest`, and is listed in `gaps`.
- A note with no tier is offered, marked `untiered`, and counted: it is never guessed into a tier.
- Practice is attached by tier (`PRACTICE`); the counts are those of the assigned notes.

- `requires` adds background (#263): a note on the learner's path (assigned or nearest) that
  requires a note not on it gets that note as a `background` unit, marked `neededBy` with the ids
  that need it, and so on down its own `requires`. A required note already listed (offered or
  untiered) changes status in place. One the syllabus does not list (another subject, placed or
  not) is inserted just before the first note that needs it. No bridging module is built. Today
  every edge stays inside one subject and points at the same or a lower tier (`tier_inversion`
  is 0), so no learner's path changes yet.

Reads the public catalog only: a private course, module or lesson never appears.
"""

from __future__ import annotations

from typing import Any

from librarian.courses.depth import DEPTHS, TIERS, covered
from librarian.courses.loader import Catalog, outline

FOUNDATIONS, PRACTITIONER, SPECIALIST = TIERS
INTRO, CORE, DEEP = DEPTHS

ASSIGNED, OFFERED, NEAREST, UNTIERED = "assigned", "offered", "nearest", "untiered"
BACKGROUND = "background"  # not at the learner's tier, but a note on their path requires it
# A unit is a note: readmes, references and practice files carry no tier and are not listed.
# The importer and the chapter template write `section: Notes` on every note.
NOTES = "Notes"

# The section depths that start open for a learner on each tier; the others start collapsed.
OPEN: dict[str, tuple[str, ...]] = {
    FOUNDATIONS: (INTRO,),
    PRACTITIONER: (INTRO, CORE),
    SPECIALIST: (CORE, DEEP),
}

# What a learner on each tier practises with. Drill difficulties are in the order they are served.
# `labs` are the lab depths a tier is offered (a manifest entry's `depth`). A lab with no depth yet is
# offered to every tier that gets labs at all, so labelling narrows the list and never hides a lab.
PRACTICE: dict[str, dict[str, Any]] = {
    FOUNDATIONS: {
        "flashcards": [INTRO],
        "quizzes": ["choice"],
        "labs": [],
        "drills": [],
        "reading": "none",
    },
    PRACTITIONER: {
        "flashcards": [INTRO, CORE],
        "quizzes": ["choice", "worked"],
        "labs": [CORE],
        "drills": ["easy", "medium"],
        "reading": "interview-checklist",
    },
    SPECIALIST: {
        "flashcards": [CORE, DEEP],
        "quizzes": ["worked", "choice"],
        "labs": [DEEP],
        "drills": ["medium", "hard"],
        "reading": "references",
    },
}


def _status(lesson_tier: str, tier: str) -> str:
    if not lesson_tier:
        return UNTIERED
    return ASSIGNED if TIERS.index(lesson_tier) <= TIERS.index(tier) else OFFERED


def _unit(lesson: dict[str, Any], tier: str, done: set[str]) -> dict[str, Any]:
    depth = lesson.get("depth", "")
    sections = lesson.get("depthSections", {})
    return {
        "id": lesson["id"],
        "title": lesson["title"],
        "summary": lesson.get("summary", ""),
        "kind": lesson.get("kind", ""),
        "tier": lesson.get("tier", ""),
        "depth": depth,
        # Every depth the note has something at, in depth order: [] until the note is tagged.
        "depths": [d for d in DEPTHS if d in covered(depth, sections)],
        "status": _status(lesson.get("tier", ""), tier),
        "done": lesson["id"] in done,
    }


def _module(
    course_id: str, module: dict[str, Any], tier: str, focus: set[str], done: set[str]
) -> dict[str, Any]:
    lessons = [x for x in module["lessons"] if not x.get("private") and x.get("section") == NOTES]
    units = [_unit(x, tier, done) for x in lessons]
    assigned = [u for u in units if u["status"] == ASSIGNED]
    gap = ""
    if not assigned:
        above = [u for u in units if u["status"] == OFFERED]
        if above:
            nearest = min(above, key=lambda u: TIERS.index(u["tier"]))
            nearest["status"] = NEAREST
            gap = "nothing_at_tier"
        else:
            gap = "untiered" if units else "empty"
    ids = {u["id"] for u in assigned}
    mine = [x for x in lessons if x["id"] in ids]
    return {
        "id": module["id"],
        "ref": f"{course_id}/{module['id']}",
        "title": module["title"],
        "focus": f"{course_id}/{module['id']}" in focus,
        "units": units,
        "assigned": len(assigned),
        "done": sum(1 for u in assigned if u["done"]),
        "gap": gap,
        "practice": {
            "flashcards": sum(x.get("flashcardCount", 0) for x in mine),
            "questions": sum(x.get("quizCount", 0) for x in mine),
            "problems": sum(x.get("problemCount", 0) for x in mine),
        },
    }


def _add_background(cat: Catalog, subjects: list[dict[str, Any]], done: set[str]) -> None:
    """Mark or insert the notes that the learner's path `requires` (see the module docstring)."""
    where = {u["id"]: (u, m) for s in subjects for m in s["modules"] for u in m["units"]}
    queue = [
        (need, uid)
        for uid, (u, _) in where.items()
        if u["status"] in (ASSIGNED, NEAREST) and uid in cat.lessons
        for need in cat.lessons[uid].requires
    ]
    while queue:
        need, by = queue.pop(0)
        rec = cat.lessons.get(need)
        if rec is None or rec.private or rec.section != NOTES:
            continue  # a dangling or private `requires` is the curriculum check's to report
        if need in where:
            unit = where[need][0]
            if unit["status"] in (ASSIGNED, NEAREST):
                continue
            fresh = unit["status"] != BACKGROUND
        else:
            host = where[by][1]
            unit = _unit(outline(rec), SPECIALIST, done)  # status is set below
            units = host["units"]
            units.insert(next(i for i, u in enumerate(units) if u["id"] == by), unit)
            where[need] = (unit, host)
            fresh = True
        if fresh:
            unit["status"], unit["neededBy"] = BACKGROUND, []
            queue += [(n, need) for n in rec.requires]
        if by not in unit["neededBy"]:
            unit["neededBy"].append(by)


def _is_front(module: dict[str, Any]) -> bool:
    return module["id"] in ("00-start-here", "sources")


def build(
    cat: Catalog,
    placements: list[dict[str, Any]],
    interests: dict[str, Any] | None = None,
    done: set[str] | None = None,
) -> dict[str, Any]:
    """The syllabus for a learner with `placements` (rows of `intake.placements`).

    `interests` is the sitting's stored interests (its `modules` are `<course>/<module>` ids);
    `done` the lesson ids the learner has finished. A placed subject the public catalog does not
    serve is left out.
    """
    focus = set((interests or {}).get("modules") or [])
    finished = done or set()
    courses = {c["id"]: c for c in cat.courses if not c.get("private")}
    subjects: list[dict[str, Any]] = []
    gaps: list[dict[str, str]] = []
    for row in placements:
        course = courses.get(row["subject"])
        tier = row["chosen"]
        if course is None or tier not in TIERS:
            continue
        modules = [
            _module(course["id"], m, tier, focus, finished)
            for m in course["modules"]
            if not m.get("private") and not _is_front(m)
        ]
        # Stable: the learner's focus first, each group in course order.
        modules.sort(key=lambda m: not m["focus"])
        gaps += [
            {"subject": course["id"], "module": m["id"], "title": m["title"], "reason": m["gap"]}
            for m in modules
            if m["gap"]
        ]
        units = [u for m in modules for u in m["units"]]
        subjects.append(
            {
                "subject": course["id"],
                "title": course["title"],
                "tier": tier,
                "source": row.get("source", ""),
                "open": list(OPEN[tier]),
                "practice": PRACTICE[tier],
                "modules": modules,
                "assigned": sum(m["assigned"] for m in modules),
                "done": sum(m["done"] for m in modules),
                "offered": sum(1 for u in units if u["status"] == OFFERED),
                "untiered": sum(1 for u in units if u["status"] == UNTIERED),
            }
        )
    _add_background(cat, subjects, finished)
    for s in subjects:
        units = [u for m in s["modules"] for u in m["units"]]
        s["offered"] = sum(1 for u in units if u["status"] == OFFERED)
        s["untiered"] = sum(1 for u in units if u["status"] == UNTIERED)
        s["background"] = sum(1 for u in units if u["status"] == BACKGROUND)
    return {"subjects": subjects, "gaps": gaps}
