import { describe, expect, it } from "vitest";
import { layoutRing, polar, ringGeometry, sectorsOf, type AtlasPage } from "../../../utils/atlas";
import {
  cameraBetween,
  cameraTarget,
  clampView,
  easeInOut,
  MAX_VIEW_ZOOM,
  sharpDpr,
  viewToRing,
  zoomAbout,
} from "../atlasView";

describe("easeInOut", () => {
  it("starts at 0, ends at 1 and is half way at the middle", () => {
    expect(easeInOut(0)).toBe(0);
    expect(easeInOut(1)).toBe(1);
    expect(easeInOut(0.5)).toBeCloseTo(0.5);
    expect(easeInOut(0.25)).toBeLessThan(0.25);
    expect(easeInOut(0.75)).toBeGreaterThan(0.75);
  });
});

describe("clampView", () => {
  it("keeps the zoom between 1 and the maximum", () => {
    expect(clampView({ k: 0.2, x: 0, y: 0 }, 100, 100).k).toBe(1);
    expect(clampView({ k: 99, x: 0, y: 0 }, 100, 100).k).toBe(MAX_VIEW_ZOOM);
  });

  it("keeps the zoomed layer covering the stage", () => {
    // At 2x a 100px stage is 200px wide: it may move between -100 and 0.
    expect(clampView({ k: 2, x: 30, y: -500 }, 100, 100)).toEqual({ k: 2, x: 0, y: -100 });
    expect(clampView({ k: 2, x: -40, y: -60 }, 100, 100)).toEqual({ k: 2, x: -40, y: -60 });
  });

  it("changes the view in place", () => {
    const v = { k: 3, x: 10, y: 10 };
    expect(clampView(v, 100, 100)).toBe(v);
    expect(v.x).toBe(0);
  });
});

describe("zoomAbout", () => {
  it("keeps the point under the zoom where it was", () => {
    const v = { k: 1, x: 0, y: 0 };
    const before = viewToRing(v, 30, 70);
    zoomAbout(v, 2, 30, 70);
    expect(v.k).toBe(2);
    const after = viewToRing(v, 30, 70);
    expect(after.x).toBeCloseTo(before.x);
    expect(after.y).toBeCloseTo(before.y);
  });

  it("stops at the zoom limits and then does not drift", () => {
    const v = { k: 1, x: 0, y: 0 };
    zoomAbout(v, 0.5, 50, 50);
    expect(v).toEqual({ k: 1, x: 0, y: 0 });
    zoomAbout(v, 100, 50, 50);
    expect(v.k).toBe(MAX_VIEW_ZOOM);
  });
});

describe("viewToRing", () => {
  it("undoes the translate and the scale", () => {
    expect(viewToRing({ k: 1, x: 0, y: 0 }, 12, 34)).toEqual({ x: 12, y: 34 });
    expect(viewToRing({ k: 2, x: -100, y: -50 }, 0, 0)).toEqual({ x: 50, y: 25 });
  });
});

describe("sharpDpr", () => {
  it("is the device ratio at no zoom", () => {
    expect(sharpDpr(2, 1, 1000, 800)).toBe(2);
  });

  it("grows with the zoom", () => {
    expect(sharpDpr(1, 3, 1000, 800)).toBe(3);
  });

  it("stays within the pixel budget, but never below the device ratio", () => {
    const dpr = sharpDpr(1, 5, 2000, 2000);
    expect(dpr * 2000 * dpr * 2000).toBeCloseTo(16e6);
    expect(sharpDpr(2, 5, 4000, 4000)).toBe(2);
  });
});

describe("cameraTarget", () => {
  const pages: AtlasPage[] = [
    ...Array.from({ length: 4 }, (_, i) => ({ id: `a-${i}`, domain: "a" })),
    ...Array.from({ length: 2 }, (_, i) => ({ id: `b-${i}`, domain: "b" })),
  ];
  const ring = layoutRing(sectorsOf(pages, new Map(), "wiki", []));
  const g = ringGeometry(1000, 800, { left: 0, top: 0, bottom: 0, labelWidth: 100 });

  it("looks at a page's spike tip, close up", () => {
    const spike = ring.spikes[1];
    const cam = cameraTarget(ring, g, spike.sector, spike);
    const tip = polar(g, spike.angle, g.outer);
    expect(cam.x).toBeCloseTo(tip.x);
    expect(cam.y).toBeCloseTo(tip.y);
    expect(cam.k).toBe(4.5);
  });

  it("looks at the middle of a sector's rim, less close", () => {
    const arc = ring.arcs[1];
    const cam = cameraTarget(ring, g, 1, null);
    const at = polar(g, arc.mid, (g.inner + g.outer) / 2);
    expect(cam).toEqual({ x: at.x, y: at.y, k: 2.3 });
  });
});

describe("cameraBetween", () => {
  const from = { x: 0, y: 100, k: 1 };
  const to = { x: 100, y: 0, k: 4 };

  it("lands on either end", () => {
    expect(cameraBetween(from, to, 0)).toEqual(from);
    expect(cameraBetween(from, to, 1)).toEqual(to);
  });

  it("moves linearly and zooms geometrically", () => {
    const mid = cameraBetween(from, to, 0.5);
    expect(mid.x).toBe(50);
    expect(mid.y).toBe(50);
    expect(mid.k).toBeCloseTo(2);
  });
});
