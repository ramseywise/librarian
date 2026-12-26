import { describe, expect, it } from "vitest";
import { foldByDepth, openingRepeatsSummary, splitLesson } from "../lessonParts";

const code = ["```python", "a = 1", "b = 2", "c = a + b", "print(c)", "```"];
const note = [
  "Opening.", "",
  "## Idea", "", "Words.", "", ...code, "", "```text", "3", "```", "", "After.", "",
  "```python", "x = 1", "```", "",
  "```mermaid", "graph TD", "A-->B", "B-->C", "C-->D", "```", "",
  "## Pitfalls", "", "- One.", "",
  "## Try it", "", "1. Do it.", "", ...code, "", "---", "",
  "## Interview checklist", "", "| Prompt | Answer |", "|---|---|", "| Q | A |", "| `a \\| b`? | Either |", "", "---", "",
  "## Next", "", "On to the next.",
].join("\n");

describe("splitLesson", () => {
  const parts = splitLesson(note);

  it("moves a code block and its output out of the lecture, leaving a link", () => {
    expect(parts.codeCount).toBe(1);
    expect(parts.lecture).toContain("[Code 1 in Labs →](#code-1)");
    expect(parts.lecture).not.toContain("c = a + b");
    expect(parts.lecture).not.toContain("```text");
    expect(parts.code).toMatch(/^## Code from this lesson\n\n### Idea\n\n<a id="code-1"><\/a>/);
    expect(parts.code).toContain("c = a + b");
    expect(parts.code).toContain("```text\n3\n```");
  });

  it("keeps short snippets, diagrams and the other sections in the lecture", () => {
    expect(parts.lecture).toContain("x = 1");
    expect(parts.lecture).toContain("```mermaid");
    expect(parts.lecture).toContain("## Pitfalls");
    expect(parts.lecture).toContain("## Next");
    expect(parts.lecture).toContain("After.");
  });

  it("sends Try it to exercises with its code, and the checklist to review", () => {
    expect(parts.exercises).toMatch(/^## Try it/);
    expect(parts.exercises).toContain("c = a + b");
    expect(parts.exercises).not.toContain("---");
    expect(parts.review).toBe("## Review questions\n\n| Prompt | Answer |\n|---|---|\n| Q | A |\n| `a \\| b`? | Either |");
    expect(parts.lecture).not.toContain("Do it.");
    expect(parts.lecture).not.toContain("| Q | A |");
  });

  it("lists the checklist's questions as the note's objectives", () => {
    expect(parts.objectives).toBe("1. Q\n2. `a \\| b`?");
  });

  it("returns empty parts for a note with only prose", () => {
    expect(splitLesson("## A\n\nText.")).toEqual({ lecture: "## A\n\nText.", objectives: "", review: "", exercises: "", code: "", codeCount: 0 });
  });
});

describe("openingRepeatsSummary", () => {
  const summary = "Larkspur's fraud filter is 99% accurate, it flagged an order.";
  it("is true when the first paragraph opens with the summary, marks aside", () => {
    expect(openingRepeatsSummary(`\n${summary} If one in a thousand is fraud, **it is wrong**.\n\n## Next`, summary)).toBe(true);
    expect(openingRepeatsSummary(summary, summary)).toBe(true);
  });
  it("is false for a different opening, an empty summary or a note that opens on a heading", () => {
    expect(openingRepeatsSummary("Something else entirely.\n\nMore.", summary)).toBe(false);
    expect(openingRepeatsSummary("Anything.", "")).toBe(false);
    expect(openingRepeatsSummary(`## Idea\n\n${summary}`, summary)).toBe(false);
    expect(openingRepeatsSummary(`- ${summary}`, summary)).toBe(false);
  });
  it("only looks at the first paragraph", () => {
    expect(openingRepeatsSummary(`Other.\n\n${summary}`, summary)).toBe(false);
  });
});

describe("foldByDepth", () => {
  const lecture = "Opening.\n\n## Basics\n\nA.\n\n## The proof\n\n```md\n## not a heading\n```\n\nB.\n\n## Practice\n\nC.";
  const sections = { "The proof": "deep" };

  it("folds a section whose depth the tier does not open, and keeps the rest open", () => {
    const parts = foldByDepth(lecture, "core", sections, ["intro", "core"]);
    expect(parts.map((p) => [p.heading, p.depth, p.folded])).toEqual([
      ["", "core", false], ["Basics", "core", false], ["The proof", "deep", true], ["Practice", "core", false],
    ]);
    expect(parts[2].text).toContain("## not a heading"); // a heading inside a fence does not split
  });

  it("folds nothing without a placement or on an untagged note", () => {
    expect(foldByDepth(lecture, "core", sections, undefined).some((p) => p.folded)).toBe(false);
    expect(foldByDepth(lecture, "", {}, ["intro"]).some((p) => p.folded)).toBe(false);
  });

  it("loses no text", () => {
    expect(foldByDepth(lecture, "core", sections, ["core"]).map((p) => p.text).join("\n")).toBe(lecture);
  });
});
