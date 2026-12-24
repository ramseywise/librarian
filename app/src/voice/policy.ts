import type { CoursePage } from "../routes";

/**
 * Where dictation may be offered (D10). Browser recognition sends audio to the browser vendor's
 * cloud service, and interviewing answers carry personal history, so that course waits for
 * local Whisper in the conversational tier. Speech synthesis has no such limit: it only reads
 * course text, which is public.
 */
const LOCAL_ONLY_COURSES = new Set(["interviewing"]);

/** Shown beside every microphone. */
export const DICTATION_NOTICE = "Dictation in this browser uses its cloud speech service.";
export const DICTATION_BLOCKED_NOTICE = "Dictation is off in the interviewing course: answers there stay on this machine.";

function decode(value: string): string {
  try {
    return decodeURIComponent(value);
  } catch {
    return value;
  }
}

/** `id` is a course, module, lesson or deck id, as raw or encoded as the hash spells it. */
export function dictationAllowed(id: string): boolean {
  const course = decode(id).split("/").find(Boolean) ?? "";
  return !LOCAL_ONLY_COURSES.has(course.toLowerCase());
}

/**
 * Whether the chat beside `page` may offer a mic. Default deny: a page is allowed only when it
 * shows no course content (the graph is `null`) or every id it carries resolves to a course that
 * allows dictation. Study, practice and concept pages mix items from any course, the
 * interviewing one included, so they are off. Intake shows no course content, so it is on.
 * Both choices were confirmed as intended by the owner on 2026-12-24 and are pinned by
 * __tests__/policy.test.ts. A new page variant fails to compile until it is listed here.
 */
export function pageAllowsDictation(page: CoursePage | null): boolean {
  if (page === null) return true;
  switch (page.page) {
    case "login":
    case "admin":
    case "privacy":
    case "intake":
    case "syllabus":
    case "labs":
      return true;
    case "courses":
      return dictationAllowed(page.path);
    case "flashcards":
    case "slides":
      return dictationAllowed(page.deckId);
    case "quiz":
      return dictationAllowed(page.quizId);
    case "lab":
      return dictationAllowed(page.labId);
    case "study":
    case "practice":
    case "concept":
      return false;
    default: {
      const unlisted: never = page;
      return unlisted;
    }
  }
}
