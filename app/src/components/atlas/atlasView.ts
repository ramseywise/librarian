import { polar, type Ring, type RingGeometry, type Spike } from "../../utils/atlas";
import type { Camera } from "./atlasCanvas";

/**
 * The free zoom and pan: a CSS transform (`translate(x, y) scale(k)`) on the layer holding the
 * canvases. The ring is still drawn in its own coordinates.
 */
export interface View {
  k: number;
  x: number;
  y: number;
}

export const MAX_VIEW_ZOOM = 5;
/** Backing pixels per canvas when re-rendering for a zoom: past this a bigger bitmap costs more than it shows. */
const MAX_CANVAS_PX = 16e6;
const SECTOR_ZOOM = 2.3;
const PAGE_ZOOM = 4.5;

export const easeInOut = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);

/** Keeps the zoom between 1 and the maximum and the layer covering the stage. Changes `v` in place. */
export function clampView(v: View, width: number, height: number): View {
  v.k = Math.min(MAX_VIEW_ZOOM, Math.max(1, v.k));
  v.x = Math.min(0, Math.max(width * (1 - v.k), v.x));
  v.y = Math.min(0, Math.max(height * (1 - v.k), v.y));
  return v;
}

/** Zooms `v` in place by `factor` about (px, py) in stage coordinates, so that point stays put. Unclamped pan. */
export function zoomAbout(v: View, factor: number, px: number, py: number): View {
  const k = Math.min(MAX_VIEW_ZOOM, Math.max(1, v.k * factor));
  v.x = px - ((px - v.x) * k) / v.k;
  v.y = py - ((py - v.y) * k) / v.k;
  v.k = k;
  return v;
}

/** A point on the stage, in the ring's own coordinates. */
export function viewToRing(v: View, x: number, y: number): { x: number; y: number } {
  return { x: (x - v.x) / v.k, y: (y - v.y) / v.k };
}

/** The backing-store pixel ratio that keeps a canvas zoomed `viewK` times sharp, within the pixel budget. */
export function sharpDpr(base: number, viewK: number, width: number, height: number): number {
  return Math.max(base, Math.min(base * viewK, Math.sqrt(MAX_CANVAS_PX / Math.max(1, width * height))));
}

/** Where the camera stands to look at a page's spike tip, or at the middle of a sector's rim. */
export function cameraTarget(ring: Ring, g: RingGeometry, sector: number, spike: Spike | null): Camera {
  if (spike) {
    const tip = polar(g, spike.angle, g.outer);
    return { x: tip.x, y: tip.y, k: PAGE_ZOOM };
  }
  const arc = ring.arcs[sector];
  const at = polar(g, arc.mid, (g.inner + g.outer) / 2);
  return { x: at.x, y: at.y, k: SECTOR_ZOOM };
}

/** The camera a fraction `e` of the way: position linearly, zoom geometrically so it feels even. */
export function cameraBetween(from: Camera, to: Camera, e: number): Camera {
  return {
    x: from.x + (to.x - from.x) * e,
    y: from.y + (to.y - from.y) * e,
    k: from.k * (to.k / from.k) ** e,
  };
}
