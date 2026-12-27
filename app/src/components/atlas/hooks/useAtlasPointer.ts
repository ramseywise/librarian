import { useCallback, useEffect, useRef, type Dispatch, type MutableRefObject, type RefObject, type SetStateAction } from "react";
import { hitAtlas, type Cursor } from "../atlasCursor";
import type { AtlasPageInfo } from "../atlasText";
import { fillSectorTip, fillTip, hideTip, moveTip } from "../atlasTip";
import type { View } from "../atlasView";
import type { AtlasDraw } from "./useAtlasPaint";

const DRAG_SLOP = 4;

interface Options {
  draw: MutableRefObject<AtlasDraw>;
  stageRef: RefObject<HTMLDivElement>;
  hotRef: RefObject<HTMLCanvasElement>;
  tipRef: RefObject<HTMLDivElement>;
  /** The stage's page offset, refreshed on every press. */
  rect: MutableRefObject<{ left: number; top: number }>;
  view: MutableRefObject<View>;
  applyView: () => void;
  toRing: (x: number, y: number) => { x: number; y: number };
  paintHot: () => void;
  setCursor: Dispatch<SetStateAction<Cursor | null>>;
  setPeek: Dispatch<SetStateAction<Cursor | null>>;
  info: Map<string, AtlasPageInfo>;
  degree: Map<string, number>;
  taught: Set<string> | null;
  gaps: Map<string, number> | null;
}

/**
 * The hot canvas's pointer handlers. A mouse or pen hovering lights the page or sector under it,
 * fills the tooltip and sets the peek (once per frame); dragging pans once zoomed; a click that
 * didn't drag selects. Touch never hovers or drags: a tap is a click. Nothing reacts while the
 * spikes morph or the camera flies.
 */
export function useAtlasPointer({
  draw,
  stageRef,
  hotRef,
  tipRef,
  rect,
  view,
  applyView,
  toRing,
  paintHot,
  setCursor,
  setPeek,
  info,
  degree,
  taught,
  gaps,
}: Options) {
  const dragRef = useRef<{ x: number; y: number; vx: number; vy: number; moved: boolean } | null>(null);
  const suppressClick = useRef(false);
  const pendingMove = useRef<{ x: number; y: number } | null>(null);
  const moveRaf = useRef(0);

  const hitAt = useCallback((x: number, y: number) => hitAtlas(draw.current, x, y, view.current.k), [draw, view]);

  const applyHover = useCallback(() => {
    const d = draw.current;
    moveRaf.current = 0;
    const at = pendingMove.current;
    if (!at || d.raf || d.cam) return;
    const p = toRing(at.x, at.y);
    const hit = hitAt(p.x, p.y);
    const spike = hit?.kind === "spike" ? hit.spike : null;
    const sector = hit?.kind === "sector" ? hit.sector : null;
    const tip = tipRef.current;
    if (spike !== d.hover || sector !== d.hoverSector) {
      d.hover = spike;
      d.hoverSector = sector;
      paintHot();
      if (spike) setPeek({ sector: spike.sector, spike: spike.index });
      else if (sector != null) setPeek({ sector, spike: null });
      if (tip) {
        if (spike) {
          const untaught = taught != null && !taught.has(spike.id);
          fillTip(tip, info.get(spike.id), d.ring.sectors[spike.sector], degree.get(spike.id) ?? 0, untaught);
        } else if (sector != null) {
          const s = d.ring.sectors[sector];
          fillSectorTip(tip, s, gaps?.get(s.id) ?? null);
        } else hideTip(tip);
      }
      if (hotRef.current) hotRef.current.style.cursor = spike || sector != null ? "pointer" : "default";
    }
    if (tip && (spike || sector != null)) moveTip(tip, at.x, at.y, d.g);
  }, [draw, hotRef, tipRef, toRing, hitAt, setPeek, info, degree, taught, gaps, paintHot]);

  const onPointerMove = useCallback(
    (e: React.PointerEvent) => {
      if (e.pointerType === "touch") return;
      const d = draw.current;
      const drag = dragRef.current;
      if (drag && e.buttons & 1) {
        const dx = e.clientX - drag.x;
        const dy = e.clientY - drag.y;
        if (!drag.moved && Math.hypot(dx, dy) < DRAG_SLOP) return;
        if (!drag.moved) {
          drag.moved = true;
          d.hover = null;
          d.hoverSector = null;
          paintHot();
          hideTip(tipRef.current);
        }
        view.current.x = drag.vx + dx;
        view.current.y = drag.vy + dy;
        applyView();
        return;
      }
      pendingMove.current = { x: e.clientX - rect.current.left, y: e.clientY - rect.current.top };
      if (!moveRaf.current) moveRaf.current = requestAnimationFrame(applyHover);
    },
    [draw, tipRef, rect, view, applyHover, applyView, paintHot],
  );

  const onPointerLeave = useCallback(() => {
    const d = draw.current;
    pendingMove.current = null;
    d.hover = null;
    d.hoverSector = null;
    paintHot();
    hideTip(tipRef.current);
  }, [draw, tipRef, paintHot]);

  const onPointerDown = useCallback(
    (e: React.PointerEvent) => {
      const stage = stageRef.current?.getBoundingClientRect();
      if (stage) {
        rect.current.left = stage.left;
        rect.current.top = stage.top;
      }
      // Dragging pans once zoomed; a press that doesn't move is still a click.
      dragRef.current =
        e.button === 0 && e.pointerType !== "touch" && view.current.k > 1
          ? { x: e.clientX, y: e.clientY, vx: view.current.x, vy: view.current.y, moved: false }
          : null;
    },
    [stageRef, rect, view],
  );

  const onPointerUp = useCallback(() => {
    suppressClick.current = dragRef.current?.moved ?? false;
    dragRef.current = null;
  }, []);

  const onClick = useCallback(
    (e: React.MouseEvent) => {
      const d = draw.current;
      if (suppressClick.current) {
        suppressClick.current = false;
        return;
      }
      if (d.raf || d.cam) return;
      const p = toRing(e.clientX - rect.current.left, e.clientY - rect.current.top);
      const hit = hitAt(p.x, p.y);
      if (!hit) {
        setCursor(null);
        return;
      }
      const sector = hit.kind === "spike" ? hit.spike.sector : hit.sector;
      const spike = hit.kind === "spike" ? hit.spike : null;
      // A click selects a page (lighting its links) or a sector; the card reads it. Nothing
      // here leaves the atlas: the card's links move the selection instead.
      setCursor({ sector, spike: spike ? spike.index : null });
    },
    [draw, rect, toRing, hitAt, setCursor],
  );

  useEffect(() => {
    const raf = moveRaf;
    return () => cancelAnimationFrame(raf.current);
  }, []);

  return { onPointerMove, onPointerLeave, onPointerDown, onPointerUp, onClick };
}
