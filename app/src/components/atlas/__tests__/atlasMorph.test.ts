import { describe, expect, it } from "vitest";
import type { Ring } from "../../../utils/atlas";
import { SPIKE_DIM, SPIKE_FAINT, SPIKE_LIT, SPIKE_NORMAL, type SpikeFrame } from "../atlasCanvas";
import { applySpikeStates, morphStep, sameSpikes, startMorph } from "../atlasMorph";

const ring = {
  sectors: [],
  arcs: [{ sector: 0 }, { sector: 1 }],
  spikes: [
    { id: "a", sector: 0, index: 0, angle: 0.1 },
    { id: "b", sector: 0, index: 1, angle: 0.2 },
    { id: "c", sector: 1, index: 2, angle: 0.3 },
  ],
} as unknown as Ring;

const frame = (angle: number[], color: string[]): SpikeFrame => ({
  angle: Float64Array.from(angle),
  tip: Float64Array.from(angle.map(() => 50)),
  color,
  state: new Uint8Array(angle.length),
});

describe("applySpikeStates", () => {
  it("leaves every spike normal with no filter, search or curriculum", () => {
    const states = new Uint8Array(3);
    expect(applySpikeStates(ring, states, null, null, null)).toEqual({ anyActive: false, dimSectors: null });
    expect([...states]).toEqual([SPIKE_NORMAL, SPIKE_NORMAL, SPIKE_NORMAL]);
  });

  it("dims what the filter leaves out, and the sectors with nothing left", () => {
    const states = new Uint8Array(3);
    const out = applySpikeStates(ring, states, null, new Set(["a"]), null);
    expect([...states]).toEqual([SPIKE_NORMAL, SPIKE_DIM, SPIKE_DIM]);
    expect(out.anyActive).toBe(true);
    expect([...out.dimSectors!]).toEqual([1]);
  });

  it("lets a search override the filter", () => {
    const states = new Uint8Array(3);
    applySpikeStates(ring, states, new Set(["c"]), new Set(["a", "b"]), null);
    expect([...states]).toEqual([SPIKE_DIM, SPIKE_DIM, SPIKE_LIT]);
  });

  it("draws untaught pages faint, but a lit one stays lit", () => {
    const states = new Uint8Array(3);
    applySpikeStates(ring, states, null, null, new Set(["a"]));
    expect([...states]).toEqual([SPIKE_NORMAL, SPIKE_FAINT, SPIKE_FAINT]);
    applySpikeStates(ring, states, new Set(["b", "c"]), null, new Set(["a"]));
    expect([...states]).toEqual([SPIKE_DIM, SPIKE_LIT, SPIKE_LIT]);
  });
});

describe("sameSpikes", () => {
  it("needs the same pages in the same order", () => {
    expect(sameSpikes(["a", "b", "c"], ring)).toBe(true);
    expect(sameSpikes(["a", "c", "b"], ring)).toBe(false);
    expect(sameSpikes(["a", "b"], ring)).toBe(false);
  });
});

describe("startMorph and morphStep", () => {
  const target = frame([0.1, 0.2, 0.3], ["red", "red", "blue"]);
  // "b" was elsewhere, "a" was not on the old ring, "c" did not move.
  const before = { ids: ["c", "b"], spikes: frame([0.3, 1.2], ["blue", "green"]) };

  it("starts each spike where it was, and a new page where it ends", () => {
    const m = startMorph(before, ring, target, target.state);
    expect([...m.frame.angle]).toEqual([0.1, 1.2, 0.3]);
    expect(m.frame.color).toEqual(["red", "green", "blue"]);
    expect(m.frame.tip).toBe(target.tip);
    expect(m.frame.state).toBe(target.state);
    expect(m.frame.angle).not.toBe(m.fromAngle);
  });

  it("lands every spike on its target, in its target colour", () => {
    const m = startMorph(before, ring, target, target.state);
    morphStep(m, 1);
    [...m.frame.angle].forEach((a, i) => expect(a).toBeCloseTo(target.angle[i]));
    expect(m.frame.color).toEqual(target.color);
  });

  it("moves later spikes later, and changes colour halfway", () => {
    const later = startMorph({ ids: ["a", "b", "c"], spikes: frame([1, 1, 1], ["x", "x", "x"]) }, ring, target, target.state);
    morphStep(later, 0);
    expect([...later.frame.angle]).toEqual([1, 1, 1]);
    morphStep(later, 0.4);
    const moved = [...later.frame.angle].map((a) => Math.abs(1 - a));
    expect(moved[0]).toBeGreaterThan(moved[1]);
    expect(moved[1]).toBeGreaterThan(moved[2]);
    expect(later.frame.color[0]).toBe("red"); // past half way
    expect(later.frame.color[2]).toBe("x"); // not yet
  });
});
