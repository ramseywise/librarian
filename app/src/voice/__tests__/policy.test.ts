import { describe, expect, it } from "vitest";
import type { CoursePage } from "../../routes";
import { pageAllowsDictation } from "../policy";

// One row per CoursePage variant (and the graph, `null`). Adding a variant without a row here is
// a gap; adding one without a case in pageAllowsDictation does not compile.
const CASES: [CoursePage | null, boolean][] = [
  [null, true],
  [{ page: "login" }, true],
  [{ page: "admin" }, true],
  [{ page: "privacy" }, true],
  [{ page: "intake" }, true],
  [{ page: "syllabus" }, true],
  [{ page: "labs" }, true],
  [{ page: "courses", path: "" }, true],
  [{ page: "courses", path: "maths/m1" }, true],
  [{ page: "courses", path: "interviewing/rounds" }, false],
  [{ page: "flashcards", deckId: "maths/m1" }, true],
  [{ page: "flashcards", deckId: "interviewing/rounds" }, false],
  [{ page: "slides", deckId: "Interviewing%2Frounds" }, false],
  [{ page: "quiz", quizId: "maths/m1/l1" }, true],
  [{ page: "quiz", quizId: "interviewing/rounds" }, false],
  [{ page: "lab", labId: "maths/labs/one" }, true],
  [{ page: "lab", labId: "interviewing/labs/one" }, false],
  // Mixed content from any course, interviewing included: default deny.
  [{ page: "study" }, false],
  [{ page: "practice" }, false],
  [{ page: "concept", conceptId: "rag/chunking" }, false],
];

describe("pageAllowsDictation", () => {
  it("covers every CoursePage variant", () => {
    const variants = new Set(CASES.map(([p]) => p?.page ?? "graph"));
    expect(variants).toEqual(
      new Set([
        "graph", "login", "admin", "privacy", "intake", "syllabus", "labs", "courses",
        "flashcards", "slides", "quiz", "lab", "study", "practice", "concept",
      ]),
    );
  });

  it.each(CASES)("%j → %s", (page, allowed) => {
    expect(pageAllowsDictation(page)).toBe(allowed);
  });
});
