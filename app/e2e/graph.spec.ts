import { expect, test } from "@playwright/test";
import { mockApi } from "./support/mockApi";

// Issue #216: "Graph: select, navigate, scope, reading card".

test.describe("graph", () => {
  test("atlas opens a sector, a click selects a page into the Reading card", async ({ page }) => {
    await mockApi(page);
    await page.goto("/#/map/domain/alpha");

    const cards = page.locator(".wiki-node");
    await expect(cards).toHaveCount(4);

    // Select: a click fills the Reading slot, and its header names the page.
    await cards.filter({ hasText: "Alpha Two" }).click();
    const reading = page.getByRole("region", { name: "Reading" });
    await expect(reading.getByRole("heading", { name: "Alpha Two" }).or(reading.getByText("Alpha Two").first())).toBeVisible();
    await expect(reading).toContainText("Synthetic summary of Alpha Two.");
    // Reading card shows the page's links as related pages, and its file.
    await expect(reading).toContainText("Alpha One");
    await expect(reading).toContainText("Alpha Four");
    await expect(reading).toContainText("alpha-two.md");
    // A selection is not a navigation: the level in the address stays the sector's.
    expect(page.url()).toMatch(/#\/map\/domain\/alpha$/);

    // The card's close button clears it again.
    await reading.getByRole("button", { name: /close|✕/i }).first().click();
    await expect(reading).toContainText("Click a page on the map to read it here");
  });

  test("navigate: double-click opens the page's level, Escape steps back up to the atlas", async ({ page }) => {
    await mockApi(page);
    await page.goto("/#/map/domain/alpha");
    await page.locator(".wiki-node", { hasText: "Alpha Two" }).dblclick();
    await expect(page).toHaveURL(/#\/map\/domain\/alpha\/alpha-two$/);
    // A page level draws the neighbourhood, including pages of the other directory.
    await expect(page.locator(".wiki-node", { hasText: "Beta One" })).toBeVisible();

    await page.keyboard.press("Escape");
    await expect(page).toHaveURL(/#\/map\/domain\/alpha$/);
    await page.keyboard.press("Escape");
    await expect(page).toHaveURL(/#\/map\/domain$/);
    await expect(page.getByRole("application")).toBeVisible(); // the atlas canvas
  });

  test("navigate: a link in the Reading card opens that page", async ({ page }) => {
    await mockApi(page);
    await page.goto("/#/map/domain/alpha");
    await page.locator(".wiki-node", { hasText: "Alpha Two" }).click();
    const reading = page.getByRole("region", { name: "Reading" });
    await reading.getByRole("button", { name: "Alpha Four" }).or(reading.getByText("Alpha Four")).first().click();
    await expect(reading).toContainText("Synthetic summary of Alpha Four.");
  });

  test("a stale or unknown page route falls back to the atlas", async ({ page }) => {
    await mockApi(page);
    await page.goto("/#/map/domain/alpha/not-a-page");
    await expect(page).toHaveURL(/#\/$|#\/map\/domain$/);
    await expect(page.getByRole("application")).toBeVisible();
  });

  test("scope: a Browse & filter topic chip narrows the atlas and All nodes to that directory", async ({ page }) => {
    // Tall viewport on purpose: at 1280x720 the dock's scroll area collapses to 0px once a filter
    // is active, so the chips and Clear cannot be reached (reported on issue #216, not worked around).
    await page.setViewportSize({ width: 1280, height: 1000 });
    await mockApi(page);
    await page.goto("/");
    await page.getByRole("button", { name: /Browse & filter/ }).click();
    const dock = page.locator("#app-map-dock");
    await dock.getByRole("button", { name: "Wiki", exact: true }).click();
    await expect(dock).toContainText("No filter");

    await dock.getByRole("button", { name: /^beta/ }).first().click();
    await expect(dock).not.toContainText("No filter");
    await expect(page.getByRole("button", { name: /Browse & filter/ })).toContainText("1 active");
    await expect(page.locator(".atlas")).toContainText("5 of 9");

    // All nodes draws exactly the filtered pages on one canvas.
    await dock.getByRole("button", { name: /All nodes/ }).click();
    await expect(page).toHaveURL(/#\/map\/all/);
    await expect(page.locator(".wiki-node")).toHaveCount(5);
    await expect(page.locator(".wiki-node", { hasText: "Alpha One" })).toHaveCount(0);

    // Clearing the filter brings every page back.
    await dock.getByRole("button", { name: "Clear" }).click();
    await expect(page.locator(".wiki-node")).toHaveCount(9);
  });

  test("scope: the sector level draws only that directory", async ({ page }) => {
    await mockApi(page);
    await page.goto("/#/map/domain/beta");
    await expect(page.locator(".wiki-node")).toHaveCount(5);
    await expect(page.locator(".wiki-node", { hasText: "Alpha One" })).toHaveCount(0);
  });
});
