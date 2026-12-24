"""Two users, one server: what one writes, the other never sees.

Each per-user store has a two-user test somewhere in the suite; `COVERED_BY` names it, and a new
table with a `user_id` column fails `test_every_per_user_table_is_accounted_for` until it is added
there. This file holds the HTTP-level tests that did not exist elsewhere: API keys and the
flashcard, quiz, quiz-reveal and drill results.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import librarian.api.main as main_module
from librarian import accounts
from librarian.api.security import chat_limiter
from librarian.config import get_settings
from librarian.courses import attempts
from librarian.courses import catalog as courses
from librarian.db import get_engine, tables

TOKEN = "tenant-token-0123456789abcdef"
MOD = "gen-ai/01-rag"

# table -> the test that proves a second user cannot read or change the first one's rows.
COVERED_BY: dict[str, str] = {
    "attempts": "this file (flashcards, quiz, reveal, drills) and tests/api/test_attempts.py",
    "chat_usage": "tests/api/test_accounts.py::test_one_members_cap_trips_without_stopping_another",
    "audit": "admin-only: test_route_table_access.py refuses a member on /api/admin/audit",
    "sessions": "tests/api/test_auth.py (a session is its user's cookie)",
    "api_keys": "this file (test_one_users_keys_are_invisible_to_another)",
    "progress": "tests/api/test_progress.py",
    "feedback": "tests/api/test_feedback.py (mine and delete are the author's)",
    "intakes": "tests/api/test_intake.py (its responses hang off the intake, with no user_id)",
    "placements": "tests/api/test_intake.py",
}


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


@pytest.fixture(autouse=True)
def _fresh(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[None]:
    monkeypatch.setenv("LIBRARIAN_API_TOKEN", TOKEN)
    monkeypatch.setenv("LIBRARIAN_OWNER_EMAIL", "owner@example.com")
    get_settings.cache_clear()
    chat_limiter.reset()
    root = tmp_path / "courses"
    _write(root / "gen-ai" / "_course.md", "---\ntitle: Gen AI\n---\n")
    _write(root / "gen-ai" / "01-rag" / "_module.md", "---\ntitle: RAG\n---\n")
    _write(root / "gen-ai" / "01-rag" / "intro.md", "---\ntitle: Intro\n---\n\nBody.\n")
    _write(
        root / "gen-ai" / "01-rag" / "_quiz.md",
        "---\nquestions:\n"
        "- {id: q1, prompt: 'Which?', options: [a, b, c], answer: b, explanation: 'B.'}\n"
        "- {id: w1, prompt: 'Work it', answer: '3', explanation: 'Three.', hint: 'Count.'}\n"
        "---\n",
    )
    _write(
        root / "gen-ai" / "01-rag" / "_flashcards.md",
        "---\ncards:\n- {front: F, back: B}\n---\n",
    )
    _write(
        root / "gen-ai" / "01-rag" / "d-easy.md",
        "---\ntitle: d-easy\nkind: drill\ntrack: sql\ndifficulty: easy\n---\n\nDrill.\n",
    )
    monkeypatch.setattr(courses, "COURSES_DIR", root)
    monkeypatch.setattr(courses, "WIKI_DIR", tmp_path / "wiki")
    monkeypatch.setattr(courses, "LESSON_VEC_CACHE", tmp_path / "cache" / "lessons.npz")
    monkeypatch.setattr(courses, "_semantic_neighbours", lambda texts, ids: None)
    courses._load.cache_clear()
    yield
    courses._load.cache_clear()
    monkeypatch.undo()
    get_settings.cache_clear()
    chat_limiter.reset()


@pytest.fixture()
def client() -> Iterator[TestClient]:
    with TestClient(main_module.app) as c:
        yield c


def _member(email: str) -> dict[str, str]:
    engine = get_engine()
    accounts.add_user(engine, email, name=email.split("@")[0])
    key = accounts.create_key(engine, email, scopes="read write")[1]
    return {"Authorization": f"Bearer {key}"}


def _user_id(email: str) -> str:
    user = accounts.get_user(get_engine(), email)
    assert user is not None
    return user.id


def test_every_per_user_table_is_accounted_for() -> None:
    per_user = {t.name for t in tables.metadata.sorted_tables if "user_id" in t.c}
    assert per_user == set(COVERED_BY), (
        "a table with a user_id column needs a two-user test; add it to COVERED_BY"
    )


def test_one_users_keys_are_invisible_to_another(client: TestClient) -> None:
    a, b = _member("a@example.com"), _member("b@example.com")
    made = client.post("/api/me/keys", json={"name": "mine"}, headers=a).json()
    assert made["id"] in [k["id"] for k in client.get("/api/me/keys", headers=a).json()]
    assert made["id"] not in [k["id"] for k in client.get("/api/me/keys", headers=b).json()]
    # B cannot revoke A's key, and the key keeps working.
    assert client.delete(f"/api/me/keys/{made['id']}", headers=b).status_code == 404
    assert (
        client.get("/api/me", headers={"Authorization": f"Bearer {made['key']}"}).status_code == 200
    )
    assert client.delete(f"/api/me/keys/{made['id']}", headers=a).status_code == 204
    assert (
        client.get("/api/me", headers={"Authorization": f"Bearer {made['key']}"}).status_code == 401
    )
    # A key reads as its own user, never as another.
    assert client.get("/api/me", headers=b).json()["email"] == "b@example.com"


def test_study_results_belong_to_the_user_who_posted_them(client: TestClient) -> None:
    a, b = _member("a@example.com"), _member("b@example.com")
    post = client.post
    assert post(
        "/api/courses/flashcard-results",
        json={"deck": MOD, "card": "0", "result": "knew"},
        headers=a,
    ).json() == {"logged": True}
    assert post(
        "/api/courses/quiz-results",
        json={"quiz": MOD, "question": "q1", "choice": "b"},
        headers=a,
    ).json()["logged"]
    assert post(
        "/api/courses/quiz-reveal",
        json={"quiz": MOD, "question": "w1", "what": "solution"},
        headers=a,
    ).json()["logged"]
    assert post(
        "/api/courses/drill-results",
        json={"drill": f"{MOD}/d-easy", "result": "pass", "answer": "A's typed answer"},
        headers=a,
    ).json() == {"logged": True}
    # What A typed is A's alone: B's read of the same drill is empty, and stays B's after B answers.
    answers_url = f"/api/courses/drill-answers/{MOD}/d-easy"
    assert [x["answer"] for x in client.get(answers_url, headers=a).json()["answers"]] == [
        "A's typed answer"
    ]
    assert client.get(answers_url, headers=b).json()["answers"] == []
    assert client.get(answers_url).status_code == 401

    a_id, b_id = _user_id("a@example.com"), _user_id("b@example.com")
    kinds = ["flashcard", "mcq", "drill"]
    assert len(attempts.attempts(a_id, kinds)) >= 4
    assert attempts.attempts(b_id, kinds) == []

    # The reads agree: B starts from nothing while A's levels have moved.
    a_levels = client.get("/api/courses/study-progress", headers=a).json()[MOD]
    b_levels = client.get("/api/courses/study-progress", headers=b).json()[MOD]
    assert a_levels["cards"]["right"] == 1 and a_levels["choice"]["right"] == 1
    assert b_levels["cards"]["right"] == 0 and b_levels["choice"]["right"] == 0
    assert b_levels["choice"]["redo"] == 0
    practice = {d["id"]: d for d in client.get("/api/courses/practice", headers=b).json()}
    assert all(not d.get("attempts") for d in practice.values())

    # B answering wrongly does not undo A's right answer.
    post(
        "/api/courses/quiz-results",
        json={"quiz": MOD, "question": "q1", "choice": "a"},
        headers=b,
    )
    assert client.get("/api/courses/study-progress", headers=a).json()[MOD]["choice"]["right"] == 1
    assert client.get("/api/courses/study-progress", headers=b).json()[MOD]["choice"]["redo"] == 1
