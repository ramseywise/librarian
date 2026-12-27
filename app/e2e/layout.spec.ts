import { expect, test } from "@playwright/test";
import { mockApi } from "./support/mockApi";

// Issue #216: "Narrow layout: nav drawer, chat focus and Escape" and "Sidebar state is remembered
// across reloads". Narrow is below 1100px (NARROW_QUERY).

test.describe("narrow layout", () => {
  test.use({ viewport: { width: 800, height: 900 } });

  test.beforeEach(async ({ page }) => {
    await mockApi(page);
    await page.goto("/");
    await expect(page.getByRole("application")).toBeVisible();
  });

  test("the nav is a modal drawer: Menu opens it, focus moves in, the page behind is inert, Escape closes and refocuses Menu", async ({ page }) => {
    const menu = page.getByRole("button", { name: "Show navigation" });
    const nav = page.getByRole("navigation", { name: "Sections" });
    await expect(nav).toBeHidden();
    await expect(menu).toHaveAttribute("aria-expanded", "false");

    await menu.click();
    await expect(nav).toBeVisible();
    await expect(page.getByRole("button", { name: "Hide navigation" })).toHaveAttribute("aria-expanded", "true");
    await expect(nav.getByRole("link", { name: "Graph" })).toBeFocused();
    expect(await page.locator("main.app-main").evaluate((m) => (m as HTMLElement).inert)).toBe(true);

    await page.keyboard.press("Escape");
    await expect(nav).toBeHidden();
    await expect(page.getByRole("button", { name: "Show navigation" })).toBeFocused();
    expect(await page.locator("main.app-main").evaluate((m) => (m as HTMLElement).inert)).toBe(false);
  });

  test("the backdrop closes the drawer, and so does picking a destination", async ({ page }) => {
    const nav = page.getByRole("navigation", { name: "Sections" });
    await page.getByRole("button", { name: "Show navigation" }).click();
    await expect(nav).toBeVisible();
    await page.locator(".app-sidenav-backdrop").click({ position: { x: 780, y: 450 } });
    await expect(nav).toBeHidden();

    await page.getByRole("button", { name: "Show navigation" }).click();
    await nav.getByRole("link", { name: "Study" }).click();
    await expect(page).toHaveURL(/#\/study/);
    await expect(nav).toBeHidden();
  });

  test("widening past the breakpoint turns the open drawer back into a sidebar", async ({ page }) => {
    await page.getByRole("button", { name: "Show navigation" }).click();
    await expect(page.locator(".app-sidenav-backdrop")).toBeVisible();
    await page.setViewportSize({ width: 1300, height: 900 });
    await expect(page.locator(".app-sidenav-backdrop")).toHaveCount(0);
    await expect(page.getByRole("navigation", { name: "Sections" })).toBeVisible();
  });

  test("the chat starts closed, opens as a sheet with the input focused, and Escape closes it and refocuses the toggle", async ({ page }) => {
    await expect(page.locator("#chat-panel")).toHaveCount(0);
    const toggle = page.getByRole("button", { name: "Agent Chat ↗" });
    await toggle.click();
    await expect(page.locator("#chat-panel")).toBeVisible();
    await expect(page.getByRole("textbox", { name: "Ask the librarian" })).toBeFocused();

    await page.keyboard.press("Escape");
    await expect(page.locator("#chat-panel")).toHaveCount(0);
    await expect(page.getByRole("button", { name: "Agent Chat ↗" })).toBeFocused();
  });

  test("one Escape closes one thing: with the drawer over an open chat, the drawer goes first", async ({ page }) => {
    await page.getByRole("button", { name: "Agent Chat ↗" }).click();
    await expect(page.locator("#chat-panel")).toBeVisible();

    await page.getByRole("button", { name: "Show navigation" }).click();
    const nav = page.getByRole("navigation", { name: "Sections" });
    await expect(nav).toBeVisible();

    await page.keyboard.press("Escape");
    await expect(nav).toBeHidden();
    await expect(page.locator("#chat-panel")).toBeVisible();

    // Focus is back on Menu, outside the chat; the next Escape closes the chat.
    await page.keyboard.press("Escape");
    await expect(page.locator("#chat-panel")).toHaveCount(0);
  });

  test("Escape in the chat does not also step the map back a level", async ({ page }) => {
    await page.goto("/#/map/domain/alpha");
    await page.getByRole("button", { name: "Agent Chat ↗" }).click();
    await expect(page.getByRole("textbox", { name: "Ask the librarian" })).toBeFocused();
    await page.keyboard.press("Escape");
    await expect(page.locator("#chat-panel")).toHaveCount(0);
    await expect(page).toHaveURL(/#\/map\/domain\/alpha$/);
  });
});

test.describe("sidebar memory (wide)", () => {
  test.use({ viewport: { width: 1280, height: 800 } });

  test("hiding the sidebar is remembered across a reload, and showing it again is too", async ({ page }) => {
    await mockApi(page);
    await page.goto("/");
    const nav = page.getByRole("navigation", { name: "Sections" });
    await expect(nav).toBeVisible();

    await page.getByRole("button", { name: "Hide navigation" }).click();
    await expect(nav).toBeHidden();
    expect(await page.evaluate(() => localStorage.getItem("librarian:nav-hidden"))).toBe("1");

    await page.reload();
    await expect(page.getByRole("button", { name: "Show navigation" })).toHaveAttribute("aria-expanded", "false");
    await expect(page.getByRole("navigation", { name: "Sections" })).toBeHidden();

    await page.getByRole("button", { name: "Show navigation" }).click();
    expect(await page.evaluate(() => localStorage.getItem("librarian:nav-hidden"))).toBe("0");
    await page.reload();
    await expect(page.getByRole("navigation", { name: "Sections" })).toBeVisible();
  });

  test("the map level in the address survives a reload", async ({ page }) => {
    await mockApi(page);
    await page.goto("/#/map/domain/beta/beta-two");
    await expect(page.locator(".wiki-node", { hasText: "Beta Two" }).first()).toBeVisible();
    await page.reload();
    await expect(page).toHaveURL(/#\/map\/domain\/beta\/beta-two$/);
    await expect(page.locator(".wiki-node", { hasText: "Beta Two" }).first()).toBeVisible();
  });
});
