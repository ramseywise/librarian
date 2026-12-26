import type { Page, Route } from "@playwright/test";
import { atlas, graphUpdate } from "./fixtures";

type Handler = (route: Route) => Promise<void> | void;

export const json = (route: Route, body: unknown, status = 200) =>
  route.fulfill({ status, contentType: "application/json", body: JSON.stringify(body) });

const sse = (route: Route, body: string, status = 200) =>
  route.fulfill({ status, contentType: "text/event-stream", body });

export const sseResponse = sse;

export interface MockOptions {
  /** Per-path overrides, matched on `pathname` (no query). They win over the defaults. */
  overrides?: Record<string, Handler>;
  /** Send the full graph over the socket (default true). */
  socket?: boolean;
}

/** Every unmocked /api request, so a test can assert the app asked for nothing unexpected. */
export interface MockHandle {
  unmocked: string[];
  requests: { method: string; path: string; body: string | null }[];
}

const DEFAULTS: Record<string, unknown> = {
  "/api/auth/config": { methods: [], open: true },
  "/api/me": {
    id: "u1",
    email: "tester@example.test",
    name: "Tester",
    role: "admin",
    timezone: "UTC",
    scopes: [],
    chat: { spent_today_usd: 0, daily_budget_usd: null },
  },
  "/api/graph/atlas": atlas,
  "/api/graph/curriculum": { courses: [], beyond: [], primaryCourse: {}, stale: false },
  "/api/glossary": { terms: [] },
  "/api/glossary/mentions": {},
  "/api/edges/semantic": [],
  "/api/courses": [],
  "/api/courses/practice": [],
  "/api/courses/labs": { labs: [], canRun: true },
  "/api/wiki/health": { counts: {} },
};

/**
 * Mock the backend for one page: JSON for the read endpoints the map needs, the `/ws` graph
 * socket, and a 404 `{detail}` for anything else (recorded in `unmocked`). Call before `goto`.
 */
export async function mockApi(page: Page, opts: MockOptions = {}): Promise<MockHandle> {
  const handle: MockHandle = { unmocked: [], requests: [] };

  await page.route((u) => u.pathname.startsWith("/api/"), async (route) => {
    const req = route.request();
    const url = new URL(req.url());
    handle.requests.push({ method: req.method(), path: url.pathname, body: req.postData() });
    const override = opts.overrides?.[url.pathname];
    if (override) return override(route);
    if (req.method() === "GET" && url.pathname in DEFAULTS) return json(route, DEFAULTS[url.pathname]);
    handle.unmocked.push(`${req.method()} ${url.pathname}`);
    return json(route, { detail: "not mocked" }, 404);
  });

  if (opts.socket !== false) {
    await page.routeWebSocket(/\/ws$/, (ws) => {
      ws.send(JSON.stringify(graphUpdate));
    });
  }
  return handle;
}
