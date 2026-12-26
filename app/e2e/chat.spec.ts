import { expect, test, type Page } from "@playwright/test";
import { json, mockApi, sseResponse } from "./support/mockApi";
import { sseFrames } from "./support/fixtures";

// Issue #216: "Chat: stream, stop, citations, error states". The stream is mocked with a complete
// SSE body (Playwright cannot trickle chunks), or with a request that never answers for Stop.
// Not automatable here: token-by-token pacing and scroll-follow feel while a long answer streams.

const ASK = "What links Alpha One to Beta One?";

async function ask(page: Page, text = ASK) {
  await page.getByRole("textbox", { name: "Ask the librarian" }).fill(text);
  await page.getByRole("button", { name: "Send", exact: true }).click();
}

const answer = sseFrames(
  { type: "token", content: "Alpha One links to Beta One " },
  { type: "token", content: "[page: alpha-one] and [page: beta-one]." },
  { type: "highlight", pages: ["alpha-one", "beta-one"] },
  {
    type: "grounding",
    cited: ["alpha-one", "beta-one"],
    pages_read: ["alpha-one"],
    ungrounded: ["beta-one"],
    unsupported: [],
    sources: [{ id: "alpha-one", hash: "h1" }],
  },
  { type: "done", answer_id: "a1" },
);

test.describe("chat", () => {
  test("streams an answer with citation chips, a grounding line and highlights on the map", async ({ page }) => {
    let sent: { query?: string; history?: unknown[] } = {};
    await mockApi(page, {
      overrides: {
        "/api/chat/stream": (route) => {
          sent = route.request().postDataJSON();
          return sseResponse(route, answer);
        },
        "/api/chat/citations/check": (route) =>
          json(route, { citations: [{ id: "alpha-one", status: "current" }] }),
      },
    });
    await page.goto("/");
    await ask(page);

    await expect(page.getByText(ASK)).toBeVisible();
    const reply = page.locator(".chat-panel");
    await expect(reply).toContainText("Alpha One links to Beta One");
    // Inline [page: id] markers become chips, and the grounding line lists them.
    await expect(reply.getByRole("button", { name: "Open page alpha-one" }).first()).toBeVisible();
    await expect(reply.locator(".grounding")).toContainText("sources");
    await expect(reply.locator(".grounding")).toContainText("cited but not read");
    await expect(reply.getByRole("button", { name: "Open page beta-one (cited but not read)" }).first()).toBeVisible();
    // The highlight event lights those pages on the map, with a way to clear them.
    await expect(page.getByRole("button", { name: "✕ 2 highlighted" })).toBeVisible();
    // The request carried the query; the input is free again.
    expect(sent.query).toBe(ASK);
    await expect(page.getByRole("textbox", { name: "Ask the librarian" })).toBeEnabled();

    await page.getByRole("button", { name: "✕ 2 highlighted" }).click();
    await expect(page.getByRole("button", { name: /highlighted/ })).toHaveCount(0);
  });

  test("a citation chip opens that page's level on the map", async ({ page }) => {
    await mockApi(page, {
      overrides: {
        "/api/chat/stream": (route) => sseResponse(route, answer),
        "/api/chat/citations/check": (route) => json(route, { citations: [] }),
      },
    });
    await page.goto("/");
    await ask(page);
    await page.locator(".chat-panel").getByRole("button", { name: "Open page alpha-one" }).first().click();
    await expect(page).toHaveURL(/#\/map\/domain\/alpha\/alpha-one/);
    await expect(page.locator(".wiki-node", { hasText: "Alpha One" }).first()).toBeVisible();
  });

  test("a reply with no citations says so", async ({ page }) => {
    await mockApi(page, {
      overrides: {
        "/api/chat/stream": (route) =>
          sseResponse(
            route,
            sseFrames(
              { type: "token", content: "Nothing in the wiki covers that." },
              { type: "grounding", cited: [], pages_read: [], ungrounded: [] },
              { type: "done" },
            ),
          ),
      },
    });
    await page.goto("/");
    await ask(page);
    await expect(page.locator(".grounding")).toHaveText("no citations");
  });

  test("Stop aborts a reply in flight and leaves a stopped note, then chat is usable again", async ({ page }) => {
    let calls = 0;
    await mockApi(page, {
      overrides: {
        "/api/chat/stream": (route) => {
          calls += 1;
          // First call never answers (the request stays open until the client aborts it).
          if (calls === 1) return new Promise<void>(() => {});
          return sseResponse(route, sseFrames({ type: "token", content: "Second answer." }, { type: "done" }));
        },
      },
    });
    await page.goto("/");
    await ask(page);

    const stop = page.getByRole("button", { name: "Stop generating" });
    await expect(stop).toBeVisible();
    await expect(page.getByRole("textbox", { name: "Ask the librarian" })).toBeDisabled();
    await stop.click();

    await expect(page.locator(".chat-note--stopped")).toHaveText("stopped");
    await expect(page.getByRole("button", { name: "Stop generating" })).toHaveCount(0);
    await expect(page.getByRole("textbox", { name: "Ask the librarian" })).toBeEnabled();

    await ask(page, "Try again");
    await expect(page.locator(".chat-panel")).toContainText("Second answer.");
    expect(calls).toBe(2);
  });

  test("Clear empties the conversation", async ({ page }) => {
    await mockApi(page, { overrides: { "/api/chat/stream": (route) => sseResponse(route, answer) } });
    await page.goto("/");
    await ask(page);
    await expect(page.locator(".chat-panel")).toContainText("Alpha One links to Beta One");
    await page.getByRole("button", { name: "Clear conversation" }).click();
    await expect(page.locator(".chat-panel")).not.toContainText("Alpha One links to Beta One");
    await expect(page.getByRole("button", { name: "Clear conversation" })).toBeDisabled();
  });

  test.describe("error states", () => {
    const cases: { name: string; handler: (r: import("@playwright/test").Route) => Promise<void> | void; note: string }[] = [
      {
        name: "HTTP 500",
        handler: (r) => json(r, { detail: "boom" }, 500),
        note: "Server error (HTTP 500)",
      },
      {
        name: "HTTP 429 with a detail (daily spending cap)",
        handler: (r) => json(r, { detail: "Daily chat budget reached" }, 429),
        note: "Daily chat budget reached",
      },
      {
        name: "HTTP 422 validation list",
        handler: (r) => json(r, { detail: [{ msg: "Field required", loc: ["body", "query"] }] }, 422),
        note: "Field required (query)",
      },
      {
        name: "network failure",
        handler: (r) => r.abort("connectionrefused"),
        note: "Could not reach the API",
      },
      {
        name: "stream ends before done (partial text kept)",
        handler: (r) => sseResponse(r, sseFrames({ type: "token", content: "Half an ans" })),
        note: "The response ended early",
      },
    ];
    for (const c of cases) {
      test(c.name, async ({ page }) => {
        await mockApi(page, { overrides: { "/api/chat/stream": c.handler } });
        await page.goto("/");
        await ask(page);
        await expect(page.locator(".chat-note--error")).toHaveText(c.note);
        await expect(page.locator(".chat-note--error")).toHaveAttribute("role", "alert");
        // The panel recovers: the input is enabled and Send works again.
        await expect(page.getByRole("textbox", { name: "Ask the librarian" })).toBeEnabled();
        if (c.name.startsWith("stream ends")) await expect(page.locator(".chat-panel")).toContainText("Half an ans");
      });
    }

    test("a malformed frame is skipped, the rest of the reply still lands", async ({ page }) => {
      await mockApi(page, {
        overrides: {
          "/api/chat/stream": (r) =>
            sseResponse(
              r,
              `data: {not json}\n\n${sseFrames({ type: "token", content: "Still fine." }, { type: "done" })}`,
            ),
        },
      });
      await page.goto("/");
      await ask(page);
      await expect(page.locator(".chat-panel")).toContainText("Still fine.");
      await expect(page.locator(".chat-note--error")).toHaveCount(0);
    });
  });
});
