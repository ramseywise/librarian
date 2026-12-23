import { useCallback, useEffect, useLayoutEffect, useRef } from "react";
import type { Ring, RingGeometry, Spike } from "../../../utils/atlas";
import type { AtlasField } from "../../../utils/atlasField";
import {
  clear,
  drawHot,
  drawRing,
  homeCamera,
  readPalette,
  type Camera,
  type HotFrame,
  type Palette,
  type RingFrame,
  type SpikeFrame,
} from "../atlasCanvas";
import { spikeFrameWithStates } from "../atlasFrames";
import type { StageSize } from "./useAtlasStage";

/** What the imperative drawing reads. Written in layout effects, read from handlers and rAF. */
export interface AtlasDraw {
  ring: Ring;
  g: RingGeometry;
  spikes: SpikeFrame | null;
  palette: Palette | null;
  /** The camera while it flies in or out; null at home. */
  cam: Camera | null;
  alpha: number;
  /** False while spikes morph or the camera flies: the base layer skips the field and the sector arcs. */
  structure: boolean;
  hover: Spike | null;
  hoverSector: number | null;
  cursor: Spike | null;
  cursorSector: number | null;
  dpr: number;
  dimSectors: Set<number> | null;
  anyActive: boolean;
  /** The running morph or camera frame; 0 when nothing animates. */
  raf: number;
  field: AtlasField | null;
  titles: string[];
  /** The view zoom the bitmaps were last drawn for: it lags the live zoom until it settles. */
  viewK: number;
  wikiLines: boolean;
  similar: number[];
}

/**
 * The two canvases (the base ring and the hot layer of hover and selection) and the shared draw
 * state they paint from. Sizes the backing stores and repaints on a theme switch.
 */
export function useAtlasPaint(ring: Ring, g: RingGeometry, size: StageSize) {
  const baseRef = useRef<HTMLCanvasElement>(null);
  const hotRef = useRef<HTMLCanvasElement>(null);
  const draw = useRef<AtlasDraw>({
    ring,
    g,
    spikes: null,
    palette: null,
    cam: null,
    alpha: 1,
    structure: true,
    hover: null,
    hoverSector: null,
    cursor: null,
    cursorSector: null,
    dpr: 1,
    dimSectors: null,
    anyActive: false,
    raf: 0,
    field: null,
    titles: [],
    viewK: 1,
    wikiLines: true,
    similar: [],
  });

  const paintBase = useCallback((freshPalette: boolean) => {
    const d = draw.current;
    const ctx = baseRef.current?.getContext("2d");
    if (!ctx || !d.spikes) return;
    if (freshPalette || !d.palette) d.palette = readPalette();
    const started = performance.now();
    const frame: RingFrame = {
      g: d.g,
      ring: d.ring,
      spikes: d.spikes,
      palette: d.palette,
      cam: d.cam ?? homeCamera(d.g),
      dpr: d.dpr,
      showStructure: d.structure,
      dimSectors: d.dimSectors,
      alpha: d.alpha,
      anyActive: d.anyActive,
      field: d.field,
      viewK: d.viewK,
      titles: d.titles,
    };
    drawRing(ctx, frame);
    (window as unknown as { __atlasDrawTimes?: number[] }).__atlasDrawTimes?.push(performance.now() - started);
  }, []);

  const paintHot = useCallback(() => {
    const d = draw.current;
    const ctx = hotRef.current?.getContext("2d");
    if (!ctx || !d.spikes) return;
    if (!d.palette) d.palette = readPalette();
    if (d.cam || d.raf) {
      clear(ctx, d.g, d.dpr);
      return;
    }
    const frame: HotFrame = {
      g: d.g,
      ring: d.ring,
      spikes: d.spikes,
      palette: d.palette,
      dpr: d.dpr,
      hover: d.hover,
      cursor: d.cursor,
      sector: d.hoverSector ?? d.cursorSector ?? d.hover?.sector ?? null,
      field: d.field,
      viewK: d.viewK,
      titles: d.titles,
      wikiLines: d.wikiLines,
      similar: d.similar,
    };
    drawHot(ctx, frame);
  }, []);

  /** Sets both backing stores to `width` x `height` CSS pixels at `dpr`. This clears them. */
  const resize = useCallback((width: number, height: number, dpr: number) => {
    draw.current.dpr = dpr;
    for (const canvas of [baseRef.current, hotRef.current]) {
      if (!canvas) continue;
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
    }
  }, []);

  useLayoutEffect(() => {
    resize(size.w, size.h, window.devicePixelRatio || 1);
  }, [size, resize]);

  // A theme switch: repaint with the new colours. Sector colours are resolved in spikeFrame, so a
  // sector on a CSS variable picks its colour up on the next ring; arcs resolve on every paint.
  useEffect(() => {
    const repaint = () => {
      const d = draw.current;
      if (d.spikes && !d.raf) d.spikes = spikeFrameWithStates(d.spikes, d.ring);
      paintBase(true);
      paintHot();
    };
    const observer = typeof MutationObserver === "undefined" ? null : new MutationObserver(repaint);
    observer?.observe(document.documentElement, { attributes: true, attributeFilter: ["class", "style", "data-theme"] });
    const scheme = typeof window.matchMedia === "function" ? window.matchMedia("(prefers-color-scheme: light)") : null;
    scheme?.addEventListener?.("change", repaint);
    return () => {
      observer?.disconnect();
      scheme?.removeEventListener?.("change", repaint);
    };
  }, [paintBase, paintHot]);

  return { draw, baseRef, hotRef, paintBase, paintHot, resize };
}
