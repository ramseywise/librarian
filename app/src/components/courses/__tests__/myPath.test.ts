import { beforeEach, describe, expect, it } from "vitest";
import type { SyllabusSubject } from "../../../schemas/intake";
import { labOnPath, pathNotes, readView, writeView } from "../myPath";

const unit = (id: string, status: SyllabusSubject["modules"][number]["units"][number]["status"]) => ({
  id, title: id, summary: "", tier: "practitioner", depths: [], status, done: false,
});

export function subject(tier: SyllabusSubject["tier"], labs: string[], units = [unit("a", "assigned")]): SyllabusSubject {
  return {
    subject: "c1", title: "Course One", tier, source: "", open: [],
    practice: { flashcards: [], quizzes: [], labs, drills: [], reading: "none" },
    modules: [{
      id: "m1", ref: "c1/m1", title: "Module", focus: false, units, assigned: 1, done: 0, gap: "",
      practice: { flashcards: 0, questions: 0, problems: 0 },
    }],
    assigned: 1, done: 0, offered: 0, untiered: 0,
  };
}

beforeEach(() => localStorage.clear());

describe("myPath", () => {
  it("puts the assigned and background notes on the path, not the offered or untiered ones", () => {
    const s = subject("practitioner", ["core"], [
      unit("a", "assigned"), unit("b", "background"), unit("c", "offered"), unit("d", "untiered"), unit("e", "nearest"),
    ]);
    expect([...pathNotes(s)]).toEqual(["a", "b"]);
  });

  it("offers a lab at the tier's depths, and an unlabelled lab to every tier that gets labs", () => {
    const practitioner = subject("practitioner", ["core"]);
    const foundations = subject("foundations", []);
    expect(labOnPath({ depth: "core" }, practitioner)).toBe(true);
    expect(labOnPath({ depth: "deep" }, practitioner)).toBe(false);
    expect(labOnPath({}, practitioner)).toBe(true);
    expect(labOnPath({}, foundations)).toBe(false);
    expect(labOnPath({ depth: "core" }, foundations)).toBe(false);
  });

  it("starts on My path and remembers Everything", () => {
    expect(readView()).toBe("path");
    writeView("all");
    expect(readView()).toBe("all");
    writeView("path");
    expect(readView()).toBe("path");
  });
});
