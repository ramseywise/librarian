import type { LabOutline } from "./types";
import type { SyllabusSubject } from "../../schemas/intake";

/**
 * "My path / Everything": whether the courses pages list only what the learner's syllabus gives
 * them, or the whole catalog. Remembered in localStorage; a learner with no syllabus sees everything.
 */
export type PathView = "path" | "all";

const KEY = "librarian.courses.view";

export function readView(): PathView {
  try {
    return localStorage.getItem(KEY) === "all" ? "all" : "path";
  } catch {
    return "path";
  }
}

export function writeView(view: PathView): void {
  try {
    localStorage.setItem(KEY, view);
  } catch {
    // Not remembered.
  }
}

/** The ids of the notes on the learner's path in one subject: those assigned, and the background they need. */
export function pathNotes(subject: SyllabusSubject): Set<string> {
  return new Set(
    subject.modules.flatMap((m) => m.units)
      .filter((u) => u.status === "assigned" || u.status === "background")
      .map((u) => u.id),
  );
}

/**
 * Whether a lab is on the path for a subject's tier (`practice.labs` lists the depths it offers).
 * A lab with no depth yet is offered to every tier that gets labs, as `PRACTICE` in courses/path.py says.
 */
export function labOnPath(lab: Pick<LabOutline, "depth">, subject: SyllabusSubject): boolean {
  const depths = subject.practice.labs;
  return lab.depth ? depths.includes(lab.depth) : depths.length > 0;
}
