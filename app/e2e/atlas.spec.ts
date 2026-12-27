import { expect, test } from "@playwright/test";
import { mockApi } from "./support/mockApi";

// Issue #216: "Atlas: pan, zoom, keyboard, the 'Browse as a list' control".
// Not automatable: how the canvas looks and feels (easing, hover tooltips, dot sizes).

test.describe("atlas", () => {
  test.beforeEach(async ({ page }) => {
    await mockApi(page);
    await page.goto("/");
    await expect(page.getByText("wiki pages")).toBeVisible();
  });

  const world = (page: import("@playwright/test").Page) => page.locator(".atlas-world");

  test("totals come from the atlas payload", async ({ page }) => {
    const atlas = page.locator(".atlas");
    await expect(atlas).toContainText("9");
    await expect(atlas).toContainText("8 links");
  });

  test("zoom: + zooms, - and Reset are disabled until zoomed, Reset restores", async ({ page }) => {
    const zoomOut = page.getByRole("button", { name: "Zoom out" });
    const reset = page.getByRole("button", { name: "Reset" });
    await expect(zoomOut).toBeDisabled();
    await expect(reset).toBeDisabled();

    await page.getByRole("button", { name: "Zoom in" }).click();
    await expect(page.locator(".atlas")).toHaveClass(/is-zoomed/);
    await expect(world(page)).toHaveAttribute("style", /scale\(1\.5\)/);
    await expect(zoomOut).toBeEnabled();

    await page.getByRole("button", { name: "Zoom in" }).click();
    await expect(world(page)).toHaveAttribute("style", /scale\(2\.25\)/);

    await reset.click();
    await expect(world(page)).toHaveAttribute("style", /scale\(1\)/);
    await expect(page.locator(".atlas")).not.toHaveClass(/is-zoomed/);
  });

  test("pan: dragging the zoomed canvas moves the world; a drag does not select", async ({ page }) => {
    await page.getByRole("button", { name: "Zoom in" }).click();
    await expect(page.locator(".atlas")).toHaveClass(/is-zoomed/);
    await expect.poll(async () => (await world(page).getAttribute("style")) ?? "").toMatch(/scale\(1\.5\)/);
    const before = await world(page).getAttribute("style");

    const box = (await page.getByRole("application").boundingBox())!;
    const x = box.x + box.width / 2;
    const y = box.y + box.height / 2;
    await page.mouse.move(x, y);
    await page.mouse.down();
    await page.mouse.move(x + 60, y + 40, { steps: 6 });
    await page.mouse.up();

    await expect.poll(async () => await world(page).getAttribute("style")).not.toBe(before);
    // The drag ended on the canvas without choosing a page.
    await expect(page.getByRole("region", { name: "Reading" })).toContainText("Point at a page or a sector");
  });

  test("keyboard: arrows step through pages and sectors, Escape clears", async ({ page }) => {
    const reading = page.getByRole("region", { name: "Reading" });
    await page.getByRole("application").focus();

    await page.keyboard.press("ArrowRight");
    await expect(reading).toContainText("Beta One");
    await expect(reading).toContainText("3 links");
    await expect(page.locator(".atlas [aria-live=polite]")).toContainText("Beta One");

    await page.keyboard.press("ArrowRight");
    await expect(reading).not.toContainText("3 links");

    await page.keyboard.press("ArrowDown");
    await expect(reading).toContainText("4 pages");
    await expect(reading).toContainText("Best linked");

    await page.keyboard.press("Escape");
    await expect(reading).toContainText("Point at a page or a sector");
  });

  test("Browse as a list: opens by keyboard and lists every sector", async ({ page }) => {
    const summary = page.getByText("Browse as a list");
    await summary.focus();
    await page.keyboard.press("Enter");
    const list = page.locator(".atlas-browse");
    await expect(list).toHaveAttribute("open", "");
    await expect(list).toContainText("beta");
    await expect(list).toContainText("alpha");
    // The list is the alternative to the canvas: its sectors open as groups of pages.
    await page.keyboard.press("Enter");
    await expect(list).not.toHaveAttribute("open", "");
  });

  test("a sector's Best linked pages are buttons that select the page", async ({ page }) => {
    await page.getByRole("application").focus();
    await page.keyboard.press("ArrowDown");
    const reading = page.getByRole("region", { name: "Reading" });
    await expect(reading).toContainText("Best linked");
    const first = reading.locator(".reading-list .reading-link").first();
    const title = (await first.innerText()).trim();
    await first.click();
    await expect(reading.locator(".reading-title")).toHaveText(title);
    await expect(reading).toContainText("links");
  });
});
