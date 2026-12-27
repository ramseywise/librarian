import { expect, test } from "@playwright/test";
import { json, mockApi, sseResponse } from "./support/mockApi";

// Issue #216: "Lab run output shows the provider-key note; a 429 on a study write is handled".
// The lab stream replays what src/librarian/courses/lab_runner.py emits for an online lab.
// Not automatable here: that the real runner withholds keys (covered by the Python tests).

const LAB = {
  id: "demo-lab",
  title: "Demo lab",
  course: "demo-course",
  module: "01-demo",
  path: "practice/demo.py",
  purpose: "A synthetic lab.",
  pattern: "demo",
  language: "python",
  runsOffline: false,
  hasRun: true,
  hasCheck: false,
  licence: "MIT",
  verifiedBy: "",
  run: "python demo.py",
  check: null,
  files: [{ path: "demo.py", text: "print('hello')\n" }],
  notes: [],
  canRun: true,
};

const KEY_NOTE =
  "note: this lab calls a model provider, and provider keys are not passed to labs " +
  "(ANTHROPIC_API_KEY withheld). Set LIBRARIAN_LAB_FORWARD_KEYS=1 on the API to pass them.\n";

const frames = (...events: Record<string, unknown>[]) => events.map((e) => `data: ${JSON.stringify(e)}\n\n`).join("");

test.describe("lab run", () => {
  test("output shows the provider-key note, the program output and the exit status", async ({ page }) => {
    let body: { lab?: string; mode?: string } = {};
    await mockApi(page, {
      overrides: {
        "/api/courses/labs/demo-lab": (r) => json(r, LAB),
        "/api/courses/lab-runs": (r) => {
          body = r.request().postDataJSON();
          return sseResponse(
            r,
            frames(
              { type: "start", command: "python demo.py" },
              { type: "output", stream: "stderr", text: KEY_NOTE },
              { type: "output", stream: "stdout", text: "hello\n" },
              { type: "done", exit: 0, seconds: 0.2, timedOut: false, truncated: false },
            ),
          );
        },
      },
    });
    await page.goto("/#/labs/demo-lab");
    await expect(page.getByRole("heading", { name: "Demo lab" })).toBeVisible();

    await page.getByRole("button", { name: /Run/ }).first().click();
    const out = page.locator(".lab-output");
    await expect(out).toContainText("$ python demo.py");
    await expect(out).toContainText("this lab calls a model provider, and provider keys are not passed to labs");
    await expect(out).toContainText("LIBRARIAN_LAB_FORWARD_KEYS=1");
    await expect(out).toContainText("hello");
    expect(body).toMatchObject({ lab: "demo-lab", mode: "run" });
    // Finished: no spinner, Stop is gone.
    await expect(out.getByText("running…")).toHaveCount(0);
    await expect(page.getByRole("button", { name: /Stop/ })).toHaveCount(0);
  });

  test("a refused run (429) shows the server's reason instead of output", async ({ page }) => {
    await mockApi(page, {
      overrides: {
        "/api/courses/labs/demo-lab": (r) => json(r, LAB),
        "/api/courses/lab-runs": (r) => json(r, { detail: "Too many lab runs, try again in a minute" }, 429),
      },
    });
    await page.goto("/#/labs/demo-lab");
    await page.getByRole("button", { name: /Run/ }).first().click();
    await expect(page.locator(".lab-output")).toContainText("Too many lab runs, try again in a minute");
    await expect(page.getByRole("button", { name: /Run/ }).first()).toBeEnabled();
  });

  test("Stop ends a run that never finishes", async ({ page }) => {
    await mockApi(page, {
      overrides: {
        "/api/courses/labs/demo-lab": (r) => json(r, LAB),
        "/api/courses/lab-runs": () => new Promise<void>(() => {}),
      },
    });
    await page.goto("/#/labs/demo-lab");
    await page.getByRole("button", { name: /Run/ }).first().click();
    await page.getByRole("button", { name: /Stop/ }).click();
    await expect(page.locator(".lab-output")).toContainText("Stopped");
    await expect(page.getByRole("button", { name: /Stop/ })).toHaveCount(0);
  });
});

const DECK = {
  id: "demo-deck",
  title: "Demo deck",
  course: "demo-course",
  cards: [
    { id: "c1", front: "Front one", back: "Back one", lesson: null, lessonTitle: null },
    { id: "c2", front: "Front two", back: "Back two", lesson: null, lessonTitle: null },
  ],
};

test.describe("study writes", () => {
  const deckOverrides = (result: (r: import("@playwright/test").Route) => Promise<void> | void) => ({
    "/api/courses/flashcards/demo-deck": (r: import("@playwright/test").Route) => json(r, DECK),
    "/api/courses/flashcard-results": result,
  });

  test("a 429 on a flashcard grade tells the learner it was not saved, and the deck still moves on", async ({ page }) => {
    const handle = await mockApi(page, {
      overrides: deckOverrides((r) => json(r, { detail: "Too many requests" }, 429)),
    });
    await page.goto("/#/flashcards/demo-deck");
    await expect(page.getByRole("heading", { name: "Demo deck" })).toBeVisible();
    await expect(page.locator(".flashcard")).toContainText("Front one");

    await page.locator(".flashcard").click();
    await expect(page.locator(".flashcard")).toContainText("Back one");
    await page.getByRole("button", { name: /knew/i }).first().click();

    await expect(page.getByRole("alert")).toHaveText("That grade was not saved.");
    await expect(page.locator(".flashcard")).toContainText("Front two");
    const write = handle.requests.find((q) => q.path === "/api/courses/flashcard-results");
    expect(JSON.parse(write!.body!)).toMatchObject({ deck: "demo-deck", card: "c1", result: "knew" });
  });

  test("a network failure on a grade is handled the same way", async ({ page }) => {
    await mockApi(page, { overrides: deckOverrides((r) => r.abort("connectionrefused")) });
    await page.goto("/#/flashcards/demo-deck");
    await page.locator(".flashcard").click();
    await page.getByRole("button", { name: /knew/i }).first().click();
    await expect(page.getByRole("alert")).toHaveText("That grade was not saved.");
  });

  test("a saved grade shows no warning", async ({ page }) => {
    await mockApi(page, { overrides: deckOverrides((r) => json(r, { ok: true })) });
    await page.goto("/#/flashcards/demo-deck");
    await page.locator(".flashcard").click();
    await page.getByRole("button", { name: /knew/i }).first().click();
    await expect(page.locator(".flashcard")).toContainText("Front two");
    await expect(page.getByRole("alert")).toHaveCount(0);
  });
});
