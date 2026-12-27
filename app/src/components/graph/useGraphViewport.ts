import { useCallback, useEffect, useRef, useState } from "react";
import { useNodesInitialized, useNodesState, useReactFlow } from "@xyflow/react";

import type { WikiFlowNode } from "../WikiNode";
import { fitPadding } from "../wikiGraphLayout";
import type { Field } from "../../utils/hopField";
import type { XY } from "../../utils/layout";

const FIRST_NODE_MARK = "graph:first-node";
/** A little longer than the `.is-moving` transition in graph.css. */
const MOVE_MS = 650;

type Positions = Record<string, XY>;

interface ViewportInput {
  pageNodes: WikiFlowNode[];
  positions: Positions | null;
  placed: Positions | null;
  filterIds: Set<string> | null;
  scopeIds: Set<string> | null;
  onAll: boolean;
  field: Field | null;
  levelKey: string;
  anchorId: string | null;
}

/**
 * React Flow's node state and camera: derived nodes synced in without losing drags, the fit that
 * follows a relayout, a new frame or a resize, a sector picked on the field, and the glide
 * between page levels.
 */
export function useGraphViewport({ pageNodes, positions, placed, filterIds, scopeIds, onAll, field, levelKey, anchorId }: ViewportInput) {
  const { fitView, fitBounds } = useReactFlow();
  const frame = field?.frame ?? null;

  // A new `positions` object means a relayout: take the new positions and refit. A new
  // filter or a new focused subset also refits, even when positions are unchanged. A new
  // `placed` (declutter re-ran because the rendered set changed) takes the new positions
  // without a refit, so revealed cards don't land on top of stale ones. Otherwise only
  // view flags changed: keep where the user dragged nodes to.
  const [nodes, setNodes, onNodesChange] = useNodesState<WikiFlowNode>([]);
  const lastPositions = useRef<Positions | null>(null);
  const lastPlaced = useRef<Positions | null>(null);
  const lastFrame = useRef<{ filterIds: Set<string> | null; scopeIds: Set<string> | null; onAll: boolean } | null>(null);
  const pendingFit = useRef(false);

  useEffect(() => {
    const relayout = lastPositions.current !== positions;
    lastPositions.current = positions;
    const reframe =
      lastFrame.current?.filterIds !== filterIds ||
      lastFrame.current?.scopeIds !== scopeIds ||
      lastFrame.current?.onAll !== onAll;
    lastFrame.current = { filterIds, scopeIds, onAll };
    if ((relayout || reframe) && positions) pendingFit.current = true;
    const moved = relayout || reframe || lastPlaced.current !== placed;
    lastPlaced.current = placed;
    setNodes((prev) => {
      const prevById = new Map(prev.map((n) => [n.id, n]));
      return pageNodes.map((n) => {
        const p = prevById.get(n.id);
        if (!p) return n;
        return {
          ...n,
          position: moved ? n.position : p.position,
          measured: p.measured,
          selected: p.selected,
        };
      });
    });
  }, [pageNodes, positions, placed, filterIds, scopeIds, onAll, setNodes]);

  const refit = useCallback(() => {
    const ids = filterIds;
    requestAnimationFrame(() => {
      if (ids) {
        void fitView({ nodes: [...ids].map((id) => ({ id })), padding: fitPadding(0.3), duration: 400 });
      } else if (frame) {
        // The clusters and the circle of points around them.
        void fitBounds({ x: frame.x, y: frame.y, width: frame.w, height: frame.h }, { padding: 0.03, duration: 300 });
      } else {
        void fitView({ padding: fitPadding(0.08), duration: 300 });
      }
    });
  }, [filterIds, frame, fitView, fitBounds]);
  const refitRef = useRef(refit);
  useEffect(() => {
    refitRef.current = refit;
  });
  // Cards the semantic edges place late grow the clusters without a relayout: fit again.
  const lastBounds = useRef("");
  useEffect(() => {
    const bounds = frame ? `${frame.x},${frame.y},${frame.w},${frame.h}` : "";
    if (bounds && lastBounds.current && bounds !== lastBounds.current) pendingFit.current = true;
    lastBounds.current = bounds;
    if (!pendingFit.current || !nodes.length) return;
    pendingFit.current = false;
    refit();
  }, [nodes, refit, frame]);
  // React Flow's own first fit (the `fitView` prop) runs once the cards are measured and takes in
  // the cards only: fit to the frame after it.
  const measured = useNodesInitialized();
  useEffect(() => {
    if (measured && frame) refitRef.current();
    // eslint-disable-next-line react-hooks/exhaustive-deps -- once per mount of the cards
  }, [measured]);

  // The canvas changes width when the sidebar or the chat slides: fit the level to the new room.
  const canvasRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = canvasRef.current;
    if (!el || typeof ResizeObserver === "undefined") return;
    let width = el.clientWidth;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const observer = new ResizeObserver(() => {
      if (el.clientWidth === width) return;
      width = el.clientWidth;
      clearTimeout(timer);
      timer = setTimeout(() => refitRef.current(), 250);
    });
    observer.observe(el);
    return () => {
      observer.disconnect();
      clearTimeout(timer);
    };
  }, []);

  // Picking a sector on the circle moves the view in on that part of it; the level itself, and
  // so the circle and the cards, stay as they are. Picking it again goes back out.
  const [focusSector, setFocusSector] = useState<string | null>(null);
  const pickSector = useCallback(
    (id: string) => {
      const arc = field?.arcs.find((a) => field.sectors[a.sector].id === id);
      if (!arc || id === focusSector) {
        setFocusSector(null);
        return refit();
      }
      setFocusSector(id);
      void fitBounds({ x: arc.box.x, y: arc.box.y, width: arc.box.w, height: arc.box.h }, { padding: 0.12, duration: 700 });
    },
    [field, focusSector, refit, fitBounds],
  );
  // From one page's level to another's, the cards that stay glide to their new places.
  const [moving, setMoving] = useState(false);
  const lastLevel = useRef<string | null>(null);
  useEffect(() => {
    const first = lastLevel.current === null;
    lastLevel.current = levelKey;
    setFocusSector(null);
    if (first || !anchorId) return;
    setMoving(true);
    const timer = setTimeout(() => setMoving(false), MOVE_MS);
    return () => clearTimeout(timer);
  }, [levelKey, anchorId]);

  // Navigation → first node, for anyone timing a start (see performance.getEntriesByName).
  const hasRenderedNodes = nodes.length > 0;
  useEffect(() => {
    if (hasRenderedNodes && !performance.getEntriesByName(FIRST_NODE_MARK).length) {
      performance.mark(FIRST_NODE_MARK);
    }
  }, [hasRenderedNodes]);

  return { nodes, onNodesChange, canvasRef, refit, focusSector, pickSector, moving };
}
