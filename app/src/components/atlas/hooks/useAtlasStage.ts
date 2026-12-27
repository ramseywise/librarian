import { useLayoutEffect, useRef, useState, type RefObject } from "react";

const WIDE_QUERY = "(min-width: 760px)";
const isWide = () => typeof window.matchMedia !== "function" || window.matchMedia(WIDE_QUERY).matches;

export interface StageSize {
  w: number;
  h: number;
  wide: boolean;
}

/**
 * The stage's size (state, so the ring re-lays out) and its page offset (a ref, read by pointer
 * handlers), kept current by a ResizeObserver.
 */
export function useAtlasStage(stageRef: RefObject<HTMLDivElement>) {
  const [size, setSize] = useState<StageSize>({ w: 0, h: 0, wide: true });
  const rect = useRef({ left: 0, top: 0 });

  useLayoutEffect(() => {
    const stage = stageRef.current;
    if (!stage) return;
    const measure = () => {
      const r = stage.getBoundingClientRect();
      rect.current.left = r.left;
      rect.current.top = r.top;
      const next = { w: Math.round(r.width) || 900, h: Math.round(r.height) || 640, wide: isWide() };
      setSize((prev) => (prev.w === next.w && prev.h === next.h && prev.wide === next.wide ? prev : next));
    };
    measure();
    if (typeof ResizeObserver === "undefined") return;
    const ro = new ResizeObserver(measure);
    ro.observe(stage);
    return () => ro.disconnect();
  }, [stageRef]);

  return { size, rect };
}
