import { useCallback, useEffect, useRef, useState, type MutableRefObject, type RefObject } from "react";
import { clampView, sharpDpr, viewToRing, zoomAbout, type View } from "../atlasView";
import type { AtlasDraw } from "./useAtlasPaint";
import type { StageSize } from "./useAtlasStage";

const SHARPEN_MS = 150;

interface Options {
  draw: MutableRefObject<AtlasDraw>;
  stageRef: RefObject<HTMLDivElement>;
  size: StageSize;
  paintBase: (freshPalette: boolean) => void;
  paintHot: () => void;
  resize: (width: number, height: number, dpr: number) => void;
}

/**
 * Free zoom and pan: a CSS transform on the layer holding the canvases, labels and card. The ring
 * is still drawn in its own coordinates, so hit tests map the pointer back through `toRing`.
 * The wheel zooms about the pointer; a new stage size starts from the whole ring again.
 */
export function useAtlasView({ draw, stageRef, size, paintBase, paintHot, resize }: Options) {
  const worldRef = useRef<HTMLDivElement>(null);
  const view = useRef<View>({ k: 1, x: 0, y: 0 });
  const [viewK, setViewK] = useState(1);

  const applyView = useCallback(() => {
    const { width, height } = draw.current.g;
    const v = clampView(view.current, width, height);
    if (worldRef.current) worldRef.current.style.transform = `translate(${v.x}px, ${v.y}px) scale(${v.k})`;
    setViewK(v.k);
  }, [draw]);

  /** Zoom by `factor` about a point in stage coordinates (the centre by default). */
  const zoomView = useCallback(
    (factor: number, at?: { x: number; y: number }) => {
      const { width, height } = draw.current.g;
      zoomAbout(view.current, factor, at?.x ?? width / 2, at?.y ?? height / 2);
      applyView();
    },
    [draw, applyView],
  );

  const resetView = useCallback(() => {
    view.current = { k: 1, x: 0, y: 0 };
    applyView();
  }, [applyView]);

  const toRing = useCallback((x: number, y: number) => viewToRing(view.current, x, y), []);

  // Once a zoom settles, redraw at the zoomed resolution so the scaled bitmap stays sharp, and
  // with the labels the zoom has made room for.
  useEffect(() => {
    const timer = setTimeout(() => {
      const d = draw.current;
      const { width, height } = d.g;
      const dpr = sharpDpr(window.devicePixelRatio || 1, viewK, width, height);
      const sameDpr = Math.abs(dpr - d.dpr) < 0.01;
      if (sameDpr && d.viewK === viewK) return;
      d.viewK = viewK;
      if (!sameDpr) resize(width, height, dpr);
      paintBase(false);
      paintHot();
    }, SHARPEN_MS);
    return () => clearTimeout(timer);
  }, [viewK, draw, paintBase, paintHot, resize]);

  useEffect(() => {
    const stage = stageRef.current;
    if (!stage) return;
    const onWheel = (e: WheelEvent) => {
      const d = draw.current;
      if (d.raf || d.cam) return;
      e.preventDefault();
      const r = stage.getBoundingClientRect();
      zoomView(Math.exp(-e.deltaY * 0.0015), { x: e.clientX - r.left, y: e.clientY - r.top });
    };
    stage.addEventListener("wheel", onWheel, { passive: false });
    return () => stage.removeEventListener("wheel", onWheel);
  }, [stageRef, draw, zoomView]);

  useEffect(() => resetView(), [size, resetView]);

  return { worldRef, view, viewK, applyView, zoomView, resetView, toRing };
}
