"""/api/courses: the course catalog, lessons, labs, search, practice drills, flashcards, quizzes and slides.

Routes that read or write study state (attempts, schedules, progress) are the caller's: they take
`SignedIn`, and one user never sees another's history."""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from librarian.api.security import SignedIn, compute_rate_limit, write_rate_limit
from librarian.config import get_settings
from librarian.courses import catalog as lib
from librarian.courses import lab_runner, labs, progress, slides, sources, study
from librarian.courses.attempts import ANSWER_MAX_CHARS

router = APIRouter(prefix="/api/courses")

# Files are served same-origin. An SVG carrying script would run if opened directly, so image
# responses get a CSP that forbids script and sandboxes the document; <img> use is unaffected.
_NOSNIFF = {"X-Content-Type-Options": "nosniff"}
_ASSET_CSP = "default-src 'none'; style-src 'unsafe-inline'; sandbox"


@router.get("")
def list_courses() -> list[dict[str, Any]]:
    return lib.list_courses()


@router.get("/lessons/{lesson_id:path}")
def get_lesson(lesson_id: str) -> dict[str, Any]:
    detail = lib.lesson_detail(lesson_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="lesson not found")
    return detail


@router.get("/labs")
def list_labs(
    course: str | None = None, module: str | None = None, language: str | None = None
) -> dict[str, Any]:
    """Every lab, filtered; `canRun` says whether this server runs them (a dev machine only)."""
    return {"labs": lib.list_labs(course, module, language), "canRun": lab_runner.runs_enabled()}


@router.get("/labs/{lab_id:path}")
def get_lab(lab_id: str) -> dict[str, Any]:
    detail = lib.lab_detail(lab_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="lab not found")
    return {**detail, "canRun": lab_runner.runs_enabled()}


class LabRun(BaseModel):
    lab: str = Field(min_length=1, max_length=400)
    mode: Literal["run", "check"] = "run"
    # Practice-relative path → the editor's text; only the lab's own files are accepted.
    files: dict[str, str] = Field(default_factory=dict, max_length=labs.MAX_EDITABLE_FILES)


# Runs spawn a subprocess or container: the lower (UMAP) per-user limit, on top of the runner's
# global concurrency cap of 2.
@router.post("/lab-runs", dependencies=[Depends(compute_rate_limit("lab-runs", umap=True))])
async def run_lab(body: LabRun, _: SignedIn) -> StreamingResponse:
    """Run a lab (its entry script, or its check) with the editor's files, as server-sent events.

    Dev only: 404 unless LIBRARIAN_DEV_RUN_LABS is on and public mode is off, like the slide build.
    The code runs as the server's user (see `lab_runner`), so no deployment turns this on.
    """
    if not lab_runner.runs_enabled():
        raise HTTPException(status_code=404, detail="not found")
    lab = labs.get(body.lab)
    if lab is None:
        raise HTTPException(status_code=404, detail="lab not found")
    # The file count is capped by the model (labs.MAX_EDITABLE_FILES, a 422). Size is capped per
    # file and over the whole request, since 30 files at the per-file cap would be 6 MB.
    if any(len(text) > labs.MAX_EDITABLE_BYTES for text in body.files.values()):
        raise HTTPException(status_code=413, detail="file too large")
    total = sum(len(path) + len(text) for path, text in body.files.items())
    if total > get_settings().lab_run_max_total_chars:
        raise HTTPException(status_code=413, detail="request too large")
    request = lab_runner.RunRequest(lab, body.mode, body.files)
    runner = lab_runner.get_runner()
    try:
        lab_runner.validate(request)
    except lab_runner.LabRunError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e

    async def generate() -> AsyncIterator[str]:
        async for event in runner.run(request):
            yield f"data: {json.dumps(event)}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/search", dependencies=[Depends(compute_rate_limit("course-search"))])
def search(
    q: Annotated[str, Query(max_length=200)], limit: int = Query(30, ge=1, le=50)
) -> list[dict[str, Any]]:
    return lib.search_lessons(q, limit)


@router.get("/concept/{page_id}")
def lessons_for_concept(page_id: str) -> list[dict[str, Any]]:
    return lib.lessons_for_concept(page_id)


@router.get("/practice")
def practice(
    user: SignedIn,
    track: str | None = None,
    difficulty: str | None = None,
    concept: str | None = None,
) -> list[dict[str, Any]]:
    return lib.practice_drills(user, track, difficulty, concept)


@router.get("/flashcards/{deck_id:path}")
def flashcards(user: SignedIn, deck_id: str) -> dict[str, Any]:
    deck = lib.study_deck(user, deck_id)
    if deck is None:
        raise HTTPException(status_code=404, detail="no flashcards here")
    return deck


@router.get("/flashcards-due")
def flashcards_due(user: SignedIn) -> dict[str, Any]:
    return lib.flashcards_due(user)


class CardResult(BaseModel):
    deck: str
    card: str
    result: Literal["knew", "missed"]


@router.post("/flashcard-results", dependencies=[Depends(write_rate_limit("study"))])
def flashcard_result(user: SignedIn, body: CardResult) -> dict[str, bool]:
    """A failed write returns logged=false rather than an error: it must not interrupt studying."""
    logged = lib.log_flashcard_result(user, body.deck, body.card, body.result)
    if logged is None:
        raise HTTPException(status_code=404, detail="no such card")
    return {"logged": logged}


@router.get("/quiz/{quiz_id:path}")
def quiz_deck(user: SignedIn, quiz_id: str) -> dict[str, Any]:
    """A module's or lesson's multiple-choice questions and worked problems, without the answers."""
    found = study.quiz_deck(user, quiz_id)
    if found is None:
        raise HTTPException(status_code=404, detail="no quiz here")
    return found


class QuizAnswer(BaseModel):
    quiz: str
    question: str
    choice: str
    assisted: bool = False


@router.post("/quiz-results", dependencies=[Depends(write_rate_limit("study"))])
def quiz_result(user: SignedIn, body: QuizAnswer) -> dict[str, Any]:
    """Grade one answer on the server. A failed write returns logged=false, never an error."""
    try:
        graded = study.answer_question(
            user, body.quiz, body.question, body.choice, assisted=body.assisted
        )
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    if graded is None:
        raise HTTPException(status_code=404, detail="no such question")
    return graded


class QuizReveal(BaseModel):
    quiz: str
    question: str
    what: Literal["hint", "solution"]


@router.post("/quiz-reveal", dependencies=[Depends(write_rate_limit("study"))])
def quiz_reveal(user: SignedIn, body: QuizReveal) -> dict[str, Any]:
    """A worked problem's hint or solution. It stores a miss, as the learner gave up on the question."""
    try:
        shown = study.reveal_question(user, body.quiz, body.question, body.what)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    if shown is None:
        raise HTTPException(status_code=404, detail="nothing to show")
    return shown


class DrillResult(BaseModel):
    drill: str
    result: Literal["pass", "fail", "revealed"]
    # What the learner typed. Optional; stored for its owner only (`GET /drill-answers/...`).
    answer: str | None = Field(default=None, max_length=ANSWER_MAX_CHARS)


@router.post("/drill-results", dependencies=[Depends(write_rate_limit("study"))])
def drill_result(user: SignedIn, body: DrillResult) -> dict[str, bool]:
    logged = study.record_drill(user, body.drill, body.result, body.answer)
    if logged is None:
        raise HTTPException(status_code=404, detail="no such drill")
    return {"logged": logged}


@router.get("/drill-answers/{drill:path}")
def drill_answers(user: SignedIn, drill: str) -> dict[str, Any]:
    """What the caller typed on their own past runs of one drill, newest first. Never another user's."""
    found = study.drill_answers(user, drill)
    if found is None:
        raise HTTPException(status_code=404, detail="no such drill")
    return {"drill": drill, "answers": found}


@router.get("/study")
def study_home(user: SignedIn) -> dict[str, Any]:
    """The study queue: cards and questions due, the next drill, the current module's lecture."""
    return study.home(user)


@router.get("/study-progress")
def study_progress(user: SignedIn) -> dict[str, Any]:
    """The caller's right and to-redo counts per module and level (choice, cards, worked)."""
    return study.level_progress(user)


@router.get("/progress")
def get_progress(user: SignedIn) -> dict[str, Any]:
    """The caller's opened and finished lessons, done/total per module and the last lesson."""
    return progress.summary(user)


class ProgressMark(BaseModel):
    lesson: str
    state: Literal["opened", "done"]


@router.post("/progress", dependencies=[Depends(write_rate_limit("study"))])
def mark_progress(user: SignedIn, body: ProgressMark) -> dict[str, bool]:
    """Mark a lesson opened or done. Done stays done. A failed write returns logged=false."""
    if not progress.known(body.lesson):
        raise HTTPException(status_code=404, detail="lesson not found")
    return {"logged": progress.mark(user.id, body.lesson, body.state)}


@router.get("/slides/{deck_id:path}")
def slide_deck(deck_id: str) -> dict[str, Any]:
    """A module's deck or one lecture: slide text, notes and image URLs.

    Read-only, from prebuilt files: `stale` says a dev build is due; POST .../build starts it (dev only).
    """
    found = slides.deck(deck_id)
    if found is None:
        raise HTTPException(status_code=404, detail="no slides here")
    return found


@router.post(
    "/slides/{deck_id:path}/build",
    dependencies=[Depends(compute_rate_limit("slide-build", umap=True))],
)
def slide_deck_build(deck_id: str) -> dict[str, Any]:
    """Start a background build if the deck is missing or stale, and answer as the GET does.

    Dev only: 404 unless LIBRARIAN_DEV_BUILD_SLIDES is on. A deployment has no such route, rather
    than one that refuses (403 would say the route exists and the caller lacks a right to it).
    """
    if not slides.build_enabled():
        raise HTTPException(status_code=404, detail="not found")
    found = slides.build_deck(deck_id)
    if found is None:
        raise HTTPException(status_code=404, detail="no slides here")
    return found


@router.get("/slide-image/{deck_id:path}/{n}")
def slide_image(deck_id: str, n: int) -> FileResponse:
    target = slides.image_path(deck_id, n)
    if target is None:
        raise HTTPException(status_code=404, detail="no such slide image")
    return FileResponse(target, media_type="image/png", headers=_NOSNIFF)


@router.get("/files/{file_path:path}")
def course_file(file_path: str) -> FileResponse:
    if lib.is_private_asset(file_path):
        raise HTTPException(status_code=404, detail="not found")
    target = lib.asset_path(file_path)
    if target is None:
        raise HTTPException(status_code=400, detail="invalid path")
    if not target.is_file():
        raise HTTPException(status_code=404, detail="not found")
    return FileResponse(target, headers={**_NOSNIFF, "Content-Security-Policy": _ASSET_CSP})


@router.get("/sources/{file_path:path}")
def course_source(file_path: str) -> FileResponse:
    """A file from COURSE_SOURCES_DIR (the PDF library). Local only: 404 when serving is off,
    the dir is missing, or the path is not a regular file inside it."""
    target = sources.source_file(file_path)
    if target is None:
        raise HTTPException(status_code=404, detail="source unavailable")
    return FileResponse(target, headers=_NOSNIFF)
