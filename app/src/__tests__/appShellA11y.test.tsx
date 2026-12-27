import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("../components/WikiGraph", () => ({ WikiGraph: () => <div data-testid="graph" /> }));

let narrow: boolean;

beforeEach(() => {
  narrow = false;
  window.location.hash = "";
  localStorage.clear();
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) =>
      url === "/api/auth/config"
        ? new Response(JSON.stringify({ methods: ["email"], open: false }), { status: 200 })
        : url === "/api/me"
          ? new Response(JSON.stringify({ detail: "Not signed in." }), { status: 401 })
          : new Response("[]", { status: 200 }),
    ),
  );
  vi.stubGlobal("matchMedia", (query: string) => ({
    matches: query.includes("max-width") ? narrow : !narrow,
    media: query,
    addEventListener() {},
    removeEventListener() {},
  }));
  Element.prototype.scrollIntoView = vi.fn();
});
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  window.location.hash = "";
});

async function renderApp() {
  const { default: App } = await import("../App");
  return render(<App />);
}

describe("app shell landmarks", () => {
  it("has a banner, a labelled navigation, one main and a labelled complementary column", async () => {
    window.location.hash = "#/";
    await renderApp();
    expect(screen.getByRole("banner")).toBeInTheDocument();
    expect(screen.getByRole("navigation", { name: "Sections" })).toBeInTheDocument();
    expect(screen.getAllByRole("main")).toHaveLength(1);
    expect(screen.getByRole("complementary", { name: "Agent chat" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { level: 1, name: "Wiki graph" })).toBeInTheDocument();
  });

  it("names the chat toggle's target and state", async () => {
    await renderApp();
    const toggle = screen.getByRole("button", { name: "Hide Chat" });
    expect(toggle).toHaveAttribute("aria-controls", "chat-panel");
    expect(toggle).toHaveAttribute("aria-expanded", "true");
    expect(document.getElementById("chat-panel")).not.toBeNull();
    fireEvent.click(toggle);
    expect(screen.getByRole("button", { name: "Agent Chat ↗" })).toHaveAttribute("aria-expanded", "false");
  });

  it("hides and shows the sidebar from a labelled toggle on wide screens, and remembers it", async () => {
    await renderApp();
    const toggle = screen.getByRole("button", { name: "Hide navigation" });
    expect(toggle).toHaveAttribute("aria-controls", "app-sidenav");
    expect(toggle).toHaveAttribute("aria-expanded", "true");
    fireEvent.click(toggle);
    expect(screen.getByRole("button", { name: "Show navigation" })).toHaveAttribute("aria-expanded", "false");
    expect(localStorage.getItem("librarian:nav-hidden")).toBe("1");
  });

  it("on a narrow screen, the nav drawer makes the page inert and Escape closes it, returning focus", async () => {
    narrow = true;
    await renderApp();
    const toggle = screen.getByRole("button", { name: "Show navigation" });
    fireEvent.click(toggle);
    const main = screen.getByRole("main");
    expect(main.inert).toBe(true);
    expect(screen.getByRole("button", { name: "Hide navigation" })).toHaveAttribute("aria-expanded", "true");
    fireEvent.keyDown(document, { key: "Escape" });
    expect(main.inert).toBe(false);
    expect(document.activeElement).toBe(screen.getByRole("button", { name: "Show navigation" }));
  });

  it("on a narrow screen the chat starts closed and Escape from inside it closes it and focuses the toggle", async () => {
    narrow = true;
    await renderApp();
    expect(screen.queryByRole("complementary", { name: "Agent chat" })).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Agent Chat ↗" }));
    const chat = screen.getByRole("complementary", { name: "Agent chat" });
    const input = within(chat).getByLabelText("Ask the librarian");
    expect(document.activeElement).toBe(input);
    fireEvent.keyDown(input, { key: "Escape" });
    expect(screen.queryByRole("complementary", { name: "Agent chat" })).toBeNull();
    expect(document.activeElement).toBe(screen.getByRole("button", { name: "Agent Chat ↗" }));
  });
});
