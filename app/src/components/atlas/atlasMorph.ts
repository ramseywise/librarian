import type { Ring } from "../../utils/atlas";
import { SPIKE_DIM, SPIKE_FAINT, SPIKE_LIT, SPIKE_NORMAL, type SpikeFrame } from "./atlasCanvas";
import { towards } from "./atlasFrames";
import { easeInOut } from "./atlasView";

export const MORPH_MS = 720;
const MORPH_STAGGER = 0.3;

/**
 * Writes each spike's state into `states`: lit by search or chat, dimmed by the filter, faint when
 * no lesson links it. Returns whether anything is dimmed, and then the sectors with nothing left on.
 */
export function applySpikeStates(
  ring: Ring,
  states: Uint8Array,
  lit: Set<string> | null,
  matches: Set<string> | null,
  taught: Set<string> | null,
): { anyActive: boolean; dimSectors: Set<number> | null } {
  let active = false;
  const hasSector = new Set<number>();
  ring.spikes.forEach((s, i) => {
    const inLit = lit?.has(s.id);
    const inMatch = !matches || matches.has(s.id);
    const on = lit ? !!inLit : inMatch;
    states[i] = !on ? SPIKE_DIM : inLit ? SPIKE_LIT : taught && !taught.has(s.id) ? SPIKE_FAINT : SPIKE_NORMAL;
    if (on) hasSector.add(s.sector);
    if (!on) active = true;
  });
  return {
    anyActive: active,
    dimSectors: active ? new Set(ring.arcs.map((a) => a.sector).filter((x) => !hasSector.has(x))) : null,
  };
}

/** Whether `ring` has the same pages in the same order as `ids`. */
export function sameSpikes(ids: string[], ring: Ring): boolean {
  return ids.length === ring.spikes.length && ring.spikes.every((s, i) => s.id === ids[i]);
}

export interface Morph {
  /** Where the spikes land. A filter during the morph swaps it for one with the new states. */
  target: SpikeFrame;
  /** The frame being drawn, rewritten on every tick. */
  frame: SpikeFrame;
  fromAngle: Float64Array;
  fromColor: string[];
}

/** A morph from the previous ring's spikes to `target`. A page new to the ring starts where it ends. */
export function startMorph(
  before: { spikes: SpikeFrame; ids: string[] },
  ring: Ring,
  target: SpikeFrame,
  states: Uint8Array,
): Morph {
  const fromIndex = new Map(before.ids.map((id, i) => [id, i]));
  const n = ring.spikes.length;
  const fromAngle = new Float64Array(n);
  const fromColor = new Array<string>(n);
  ring.spikes.forEach((s, i) => {
    const j = fromIndex.get(s.id);
    fromAngle[i] = j == null ? s.angle : before.spikes.angle[j];
    fromColor[i] = j == null ? target.color[i] : before.spikes.color[j];
  });
  const frame: SpikeFrame = { angle: fromAngle.slice(), tip: target.tip, color: fromColor.slice(), state: states };
  return { target, frame, fromAngle, fromColor };
}

/**
 * Moves the morph's frame to time `t` (0..1): each spike travels a little staggered round the ring,
 * and changes colour halfway so each frame still batches by colour.
 */
export function morphStep(m: Morph, t: number): void {
  const n = m.fromAngle.length;
  for (let i = 0; i < n; i++) {
    const delay = (i / n) * MORPH_STAGGER;
    const local = Math.max(0, Math.min(1, (t - delay) / (1 - MORPH_STAGGER)));
    m.frame.angle[i] = towards(m.fromAngle[i], m.target.angle[i], easeInOut(local));
    m.frame.color[i] = local < 0.5 ? m.fromColor[i] : m.target.color[i];
  }
}
