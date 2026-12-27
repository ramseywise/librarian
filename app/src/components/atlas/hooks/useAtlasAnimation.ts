import { useCallback, useEffect, useLayoutEffect, useRef, useState, type MutableRefObject, type RefObject } from "react";
import type { Ring, RingGeometry } from "../../../utils/atlas";
import type { AtlasField } from "../../../utils/atlasField";
import type { Grouping } from "../../../utils/mapRoute";
import { clear, homeCamera, type Camera, type SpikeFrame } from "../atlasCanvas";
import { spikeFrame } from "../atlasFrames";
import { applySpikeStates, MORPH_MS, morphStep, sameSpikes, startMorph, type Morph } from "../atlasMorph";
import { cameraBetween, cameraTarget, easeInOut } from "../atlasView";
import type { AtlasDraw } from "./useAtlasPaint";
import type { StageSize } from "./useAtlasStage";

const CAMERA_MS = 430;
const ZOOMED_ALPHA = 0.3;

const reducedMotion = () =>
  typeof window.matchMedia === "function" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

interface Options {
  draw: MutableRefObject<AtlasDraw>;
  hotRef: RefObject<HTMLCanvasElement>;
  paintBase: (freshPalette: boolean) => void;
  paintHot: () => void;
  size: StageSize;
  ring: Ring;
  g: RingGeometry;
  degree: Map<string, number>;
  field: AtlasField;
  titles: string[];
  grouping: Grouping;
  matches: Set<string> | null;
  lit: Set<string> | null;
  taught: Set<string> | null;
  enterFrom: { sector: string; page?: string } | null;
}

/**
 * Puts each new ring, filter and search into the draw state, morphing the spikes when the grouping
 * changed, and flies the camera out of the sector or page the map is coming back from. Both are
 * skipped under reduced motion. `moving` and `zooming` are true while either runs.
 */
export function useAtlasAnimation({
  draw,
  hotRef,
  paintBase,
  paintHot,
  size,
  ring,
  g,
  degree,
  field,
  titles,
  grouping,
  matches,
  lit,
  taught,
  enterFrom,
}: Options) {
  const [moving, setMoving] = useState(false);
  const [zooming, setZooming] = useState(enterFrom != null && !reducedMotion());
  const lastRing = useRef<{ grouping: Grouping; spikes: SpikeFrame; ids: string[] } | null>(null);
  const morph = useRef<Morph | null>(null);

  const stopAnim = useCallback(() => {
    cancelAnimationFrame(draw.current.raf);
    draw.current.raf = 0;
  }, [draw]);

  useLayoutEffect(() => {
    const d = draw.current;
    d.ring = ring;
    d.g = g;
    d.field = field;
    d.titles = titles;
    const target = spikeFrame(ring, g, degree);
    const before = lastRing.current;
    lastRing.current = { grouping, spikes: target, ids: ring.spikes.map((s) => s.id) };

    const states = target.state;
    const { anyActive, dimSectors } = applySpikeStates(ring, states, lit, matches, taught);
    d.anyActive = anyActive;
    d.dimSectors = dimSectors;

    if (!before || before.grouping === grouping || reducedMotion()) {
      if (d.raf && moving) {
        const m = morph.current;
        const sameRing = before?.grouping === grouping && sameSpikes(before.ids, ring);
        if (m && sameRing) {
          // A filter or search during the morph: it lands on the new states.
          m.target = target;
          m.frame.tip = target.tip;
          m.frame.state = states;
          return;
        }
        stopAnim(); // the ring changed under the morph, so its frames no longer line up
      }
      d.structure = true;
      d.spikes = target;
      setMoving(false);
      paintBase(true);
      paintHot();
      return;
    }

    const m = startMorph(before, ring, target, states);
    morph.current = m;
    d.spikes = m.frame;
    d.structure = false;
    d.hover = null;
    setMoving(true);
    stopAnim();
    const startedAt = performance.now();
    const tick = (now: number) => {
      const t = Math.min(1, (now - startedAt) / MORPH_MS);
      morphStep(m, t);
      paintBase(false);
      if (t < 1) {
        d.raf = requestAnimationFrame(tick);
      } else {
        d.raf = 0;
        d.spikes = m.target;
        d.structure = true;
        paintBase(true);
        paintHot();
        setMoving(false);
      }
    };
    d.raf = requestAnimationFrame(tick);
    // `moving` only guards re-entry above; it must not restart this effect.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ring, g, degree, field, titles, grouping, matches, lit, taught, paintBase, paintHot, stopAnim]);

  useEffect(() => () => cancelAnimationFrame(draw.current.raf), [draw]);

  const runCamera = useCallback(
    (from: Camera, to: Camera, alphaFrom: number, alphaTo: number, done: () => void) => {
      const d = draw.current;
      stopAnim();
      d.structure = false;
      clear(hotRef.current?.getContext("2d") ?? (null as never), d.g, d.dpr);
      const startedAt = performance.now();
      const tick = (now: number) => {
        const t = Math.min(1, (now - startedAt) / CAMERA_MS);
        const e = easeInOut(t);
        d.cam = cameraBetween(from, to, e);
        d.alpha = alphaFrom + (alphaTo - alphaFrom) * e;
        paintBase(false);
        if (t < 1) {
          d.raf = requestAnimationFrame(tick);
        } else {
          d.raf = 0;
          done();
        }
      };
      d.raf = requestAnimationFrame(tick);
    },
    [draw, hotRef, paintBase, stopAnim],
  );

  // On arrival from a focused view, once the ring has its real size.
  const entered = useRef(false);
  useEffect(() => {
    if (entered.current || !size.w || !draw.current.spikes) return;
    entered.current = true;
    if (!enterFrom || reducedMotion() || !hotRef.current?.getContext("2d")) {
      setZooming(false);
      return;
    }
    const sector = ring.sectors.findIndex((s) => s.id === enterFrom.sector);
    if (sector < 0) {
      setZooming(false);
      return;
    }
    const spike = enterFrom.page ? (ring.spikes.find((s) => s.id === enterFrom.page) ?? null) : null;
    const d = draw.current;
    runCamera(cameraTarget(d.ring, d.g, sector, spike), homeCamera(d.g), ZOOMED_ALPHA, 1, () => {
      d.cam = null;
      d.alpha = 1;
      d.structure = true;
      paintBase(false);
      paintHot();
      setZooming(false);
    });
  }, [size, enterFrom, ring, draw, hotRef, runCamera, paintBase, paintHot]);

  return { moving, zooming };
}
