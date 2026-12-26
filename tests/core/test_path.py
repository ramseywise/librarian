"""The learner's syllabus: which notes a tier assigns, what a gap looks like, and what stays out."""

from __future__ import annotations

from typing import Any

import pytest

from librarian.courses import path
from librarian.courses.loader import Catalog, LessonRec


def _lesson(lid: str, tier: str = "", **over: Any) -> dict[str, Any]:  # noqa: ANN401
    base = {"id": lid, "title": lid, "kind": "reading", "summary": "", "section": "Notes"}
    return base | ({"tier": tier} if tier else {}) | over


def _course(cid: str, modules: list[dict[str, Any]], **over: Any) -> dict[str, Any]:  # noqa: ANN401
    return {"id": cid, "title": cid.upper(), "modules": modules} | over


def _mod(mid: str, lessons: list[dict[str, Any]], **over: Any) -> dict[str, Any]:  # noqa: ANN401
    return {"id": mid, "title": mid, "lessons": lessons} | over


def _placed(subject: str, tier: str) -> dict[str, Any]:
    return {"subject": subject, "chosen": tier, "source": "test"}


def _cat(*courses: dict[str, Any]) -> Catalog:
    return Catalog(courses=list(courses), lessons={}, wiki={}, by_concept={})


MIXED = _mod(
    "01-a",
    [
        _lesson("ds/01-a/f", "foundations", flashcardCount=3),
        _lesson("ds/01-a/p", "practitioner", flashcardCount=5, quizCount=2),
        _lesson("ds/01-a/s", "specialist", problemCount=4),
    ],
)


def _statuses(built: dict[str, Any]) -> dict[str, str]:
    return {
        u["id"]: u["status"] for s in built["subjects"] for m in s["modules"] for u in m["units"]
    }


@pytest.mark.parametrize(
    ("tier", "assigned"),
    [("foundations", 1), ("practitioner", 2), ("specialist", 3)],
)
def test_a_tier_assigns_its_notes_and_those_below_and_offers_the_rest(
    tier: str, assigned: int
) -> None:
    built = path.build(_cat(_course("ds", [MIXED])), [_placed("ds", tier)])
    statuses = list(_statuses(built).values())
    assert statuses == ["assigned"] * assigned + ["offered"] * (3 - assigned)
    subject = built["subjects"][0]
    assert (subject["assigned"], subject["offered"]) == (assigned, 3 - assigned)
    assert built["gaps"] == []


def test_three_learners_get_three_different_syllabi() -> None:
    cat = _cat(_course("ds", [MIXED]))
    built = [path.build(cat, [_placed("ds", t)])["subjects"][0] for t in path.TIERS]
    assert len({tuple(_statuses({"subjects": [b]}).values()) for b in built}) == 3
    assert [b["open"] for b in built] == [["intro"], ["intro", "core"], ["core", "deep"]]
    assert [b["practice"]["drills"] for b in built] == [[], ["easy", "medium"], ["medium", "hard"]]


def test_practice_counts_come_from_the_assigned_notes_only() -> None:
    built = path.build(_cat(_course("ds", [MIXED])), [_placed("ds", "practitioner")])
    assert built["subjects"][0]["modules"][0]["practice"] == {
        "flashcards": 8,
        "questions": 2,
        "problems": 0,
    }


def test_a_module_with_nothing_at_the_tier_shows_its_nearest_note_and_is_a_gap() -> None:
    module = _mod(
        "02-b", [_lesson("ds/02-b/s", "specialist"), _lesson("ds/02-b/p", "practitioner")]
    )
    built = path.build(_cat(_course("ds", [module])), [_placed("ds", "foundations")])
    assert _statuses(built) == {"ds/02-b/s": "offered", "ds/02-b/p": "nearest"}
    assert built["gaps"] == [
        {"subject": "ds", "module": "02-b", "title": "02-b", "reason": "nothing_at_tier"}
    ]
    assert built["subjects"][0]["assigned"] == 0


def test_an_untiered_note_is_never_guessed_into_a_tier() -> None:
    module = _mod("03-c", [_lesson("ds/03-c/x")])
    built = path.build(_cat(_course("ds", [module])), [_placed("ds", "specialist")])
    assert _statuses(built) == {"ds/03-c/x": "untiered"}
    assert built["subjects"][0]["untiered"] == 1
    assert built["gaps"][0]["reason"] == "untiered"


def test_a_unit_carries_its_tier_and_every_depth_it_has_something_at() -> None:
    lesson = _lesson("ds/01-a/n", "practitioner", depth="core", depthSections={"Why": "deep"})
    built = path.build(
        _cat(_course("ds", [_mod("01-a", [lesson])])), [_placed("ds", "practitioner")]
    )
    unit = built["subjects"][0]["modules"][0]["units"][0]
    assert (unit["tier"], unit["depth"], unit["depths"]) == (
        "practitioner",
        "core",
        ["core", "deep"],
    )


def test_the_modules_the_learner_asked_for_come_first_in_course_order() -> None:
    modules = [_mod(m, [_lesson(f"ds/{m}/n", "foundations")]) for m in ("01-a", "02-b", "03-c")]
    interests = {"modules": ["ds/03-c", "ds/02-b", "other/01-a"], "interpreted": True}
    built = path.build(_cat(_course("ds", modules)), [_placed("ds", "foundations")], interests)
    got = [(m["id"], m["focus"]) for m in built["subjects"][0]["modules"]]
    assert got == [("02-b", True), ("03-c", True), ("01-a", False)]


def test_finished_notes_are_counted_among_the_assigned_only() -> None:
    done = {"ds/01-a/f", "ds/01-a/s"}
    built = path.build(_cat(_course("ds", [MIXED])), [_placed("ds", "practitioner")], done=done)
    assert built["subjects"][0]["done"] == 1


def test_private_content_and_front_matter_never_appear() -> None:
    cat = _cat(
        _course(
            "ds",
            [
                _mod("00-start-here", [_lesson("ds/00-start-here/readme", "foundations")]),
                _mod(
                    "01-a",
                    [
                        _lesson("ds/01-a/n", "foundations"),
                        _lesson("ds/01-a/secret", "foundations", private=True),
                    ],
                ),
                _mod("09-hidden", [_lesson("ds/09-hidden/n", "foundations")], private=True),
            ],
        ),
        _course("locked", [_mod("01-a", [_lesson("locked/01-a/n", "foundations")])], private=True),
    )
    built = path.build(cat, [_placed("ds", "foundations"), _placed("locked", "foundations")])
    assert _statuses(built) == {"ds/01-a/n": "assigned"}


def test_an_unknown_subject_or_tier_is_left_out() -> None:
    cat = _cat(_course("ds", [MIXED]))
    assert path.build(cat, [_placed("gone", "foundations"), _placed("ds", "expert")]) == {
        "subjects": [],
        "gaps": [],
    }


def test_only_notes_are_units() -> None:
    module = _mod(
        "01-a", [_lesson("ds/01-a/readme", section=""), _lesson("ds/01-a/lab", section="Practice")]
    )
    built = path.build(_cat(_course("ds", [module])), [_placed("ds", "practitioner")])
    assert built["subjects"][0]["modules"][0]["units"] == []
    assert built["gaps"][0]["reason"] == "empty"


def _rec(lid: str, tier: str = "", requires: tuple[str, ...] = (), **over: Any) -> LessonRec:  # noqa: ANN401
    course, module = lid.split("/")[:2]
    base: dict[str, Any] = {
        "id": lid,
        "course": course,
        "module": module,
        "title": lid,
        "summary": "",
        "order": 0,
        "section": "Notes",
        "kind": "reading",
        "source": "",
        "body": "",
    }
    return LessonRec(**(base | {"tier": tier, "requires": list(requires)} | over))


def _cat_with(recs: list[LessonRec], *courses: dict[str, Any]) -> Catalog:
    return Catalog(courses=list(courses), lessons={r.id: r for r in recs}, wiki={}, by_concept={})


def test_a_required_note_from_an_unplaced_subject_is_inserted_as_background() -> None:
    recs = [
        _rec("ml/01-a/needs", "foundations", requires=("py/02-b/basics",)),
        _rec("ml/01-a/other", "foundations"),
        _rec("py/02-b/basics", "practitioner", requires=("py/01-a/syntax",)),
        _rec("py/01-a/syntax", "foundations"),
    ]
    ml = _course(
        "ml",
        [
            _mod(
                "01-a",
                [_lesson("ml/01-a/other", "foundations"), _lesson("ml/01-a/needs", "foundations")],
            )
        ],
    )
    py = _course(
        "py",
        [
            _mod("01-a", [_lesson("py/01-a/syntax", "foundations")]),
            _mod("02-b", [_lesson("py/02-b/basics", "practitioner")]),
        ],
    )
    built = path.build(_cat_with(recs, ml, py), [_placed("ml", "foundations")])
    [subject] = built["subjects"]
    units = subject["modules"][0]["units"]
    # Inserted just before the note that needs it; and its own requirement, before it in turn.
    assert [u["id"] for u in units] == [
        "ml/01-a/other",
        "py/01-a/syntax",
        "py/02-b/basics",
        "ml/01-a/needs",
    ]
    by_id = {u["id"]: u for u in units}
    assert by_id["py/02-b/basics"]["status"] == "background"
    assert by_id["py/02-b/basics"]["neededBy"] == ["ml/01-a/needs"]
    assert by_id["py/01-a/syntax"]["neededBy"] == ["py/02-b/basics"]
    assert subject["background"] == 2
    assert subject["assigned"] == 2


def test_a_required_note_already_listed_as_offered_becomes_background_in_place() -> None:
    recs = [
        _rec("ds/01-a/f", "foundations", requires=("ds/01-a/s",)),
        _rec("ds/01-a/s", "specialist"),
        _rec("ds/01-a/p", "practitioner"),
    ]
    mod = _mod(
        "01-a",
        [
            _lesson("ds/01-a/f", "foundations"),
            _lesson("ds/01-a/p", "practitioner"),
            _lesson("ds/01-a/s", "specialist"),
        ],
    )
    built = path.build(_cat_with(recs, _course("ds", [mod])), [_placed("ds", "foundations")])
    assert _statuses(built) == {
        "ds/01-a/f": "assigned",
        "ds/01-a/p": "offered",
        "ds/01-a/s": "background",
    }
    assert built["subjects"][0]["offered"] == 1


def test_requires_never_pulls_in_private_or_unknown_notes_or_marks_assigned_ones() -> None:
    recs = [
        _rec("ds/01-a/f", "foundations", requires=("ds/01-a/g", "ds/x/gone", "ds/01-a/secret")),
        _rec("ds/01-a/g", "foundations", requires=("ds/01-a/f",)),  # a cycle ends
        _rec("ds/01-a/secret", "foundations", private=True),
    ]
    mod = _mod("01-a", [_lesson("ds/01-a/f", "foundations"), _lesson("ds/01-a/g", "foundations")])
    built = path.build(_cat_with(recs, _course("ds", [mod])), [_placed("ds", "foundations")])
    assert _statuses(built) == {"ds/01-a/f": "assigned", "ds/01-a/g": "assigned"}
    assert built["subjects"][0]["background"] == 0
