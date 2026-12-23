import { describe, expect, it } from "vitest";
import { clusterTree, layoutClusters } from "../clusterLayout";
import { degreeOf } from "../graphView";
import { hopsFrom, layoutField } from "../hopField";
import { declutter } from "../layout";
import { layoutRing, ringGeometry, type AtlasSector } from "../atlas";

const finite = (n: number) => Number.isFinite(n);

const sectors = (counts: number[]): AtlasSector[] =>
  counts.map((n, s) => ({ id: `s${s}`, label: `S${s}`, color: "#000", pageIds: Array.from({ length: n }, (_, i) => `s${s}-${i}`) }));

describe("layoutRing invariants", () => {
  const cases = [[1], [0, 5], [1, 1, 1], [400, 3, 12, 1], Array.from({ length: 40 }, (_, i) => (i % 7) + 1)];

  it.each(cases)("is deterministic, finite and keeps sector arcs apart for %j", (...counts) => {
    const input = sectors(counts);
    const a = layoutRing(input);
    expect(layoutRing(input)).toEqual(a);
    expect(a.spikes).toHaveLength(counts.reduce((x, y) => x + y, 0));
    for (const arc of a.arcs) {
      expect([arc.start, arc.end, arc.mid].every(finite)).toBe(true);
      expect(arc.end).toBeGreaterThan(arc.start);
    }
    for (let i = 1; i < a.arcs.length; i++) expect(a.arcs[i].start).toBeGreaterThan(a.arcs[i - 1].end);
    expect(a.spikes.every((s) => finite(s.angle))).toBe(true);
  });

  it("drops empty sectors rather than giving them an arc", () => {
    expect(layoutRing(sectors([0, 3, 0])).sectors).toHaveLength(1);
    expect(layoutRing([]).spikes).toEqual([]);
  });
});

describe("ringGeometry invariants", () => {
  it.each([[0, 0], [1, 1], [320, 480], [800, 600], [1920, 1080], [4000, 300]])("stays finite with a hole inside the ring at %ix%i", (w, h) => {
    const g = ringGeometry(w, h, { left: 0, top: 40, bottom: 20, labelWidth: 100 });
    for (const v of [g.cx, g.cy, g.inner, g.outer]) expect(finite(v)).toBe(true);
    expect(g.inner).toBeGreaterThan(0);
    expect(g.outer).toBeGreaterThan(g.inner);
  });
});

describe("declutter invariants", () => {
  it("never returns NaN, stays deterministic and separates a dense grid of cards", () => {
    const pos: Record<string, { x: number; y: number }> = {};
    const ids: string[] = [];
    for (let i = 0; i < 36; i++) {
      pos[`n${i}`] = { x: (i % 6) * 20, y: Math.floor(i / 6) * 10 };
      ids.push(`n${i}`);
    }
    const out = declutter(pos, ids);
    expect(declutter(pos, ids)).toEqual(out);
    for (const id of ids) expect([out[id].x, out[id].y].every(finite)).toBe(true);
    // Cards are 190x64; allow a small tolerance for the simulation's soft collision.
    for (let i = 0; i < ids.length; i++)
      for (let j = i + 1; j < ids.length; j++) {
        const a = out[ids[i]];
        const b = out[ids[j]];
        expect(Math.abs(a.x - b.x) >= 150 || Math.abs(a.y - b.y) >= 50).toBe(true);
      }
  });

  it("handles identical positions and a single card", () => {
    const same = { a: { x: 0, y: 0 }, b: { x: 0, y: 0 } };
    const out = declutter(same, ["a", "b"]);
    expect(out.a).not.toEqual(out.b);
    expect([out.a.x, out.a.y, out.b.x, out.b.y].every(finite)).toBe(true);
    expect(declutter({ a: { x: 3, y: 4 } }, ["a"])).toEqual({ a: { x: 3, y: 4 } });
  });
});

describe("layoutClusters invariants", () => {
  const edges = [
    ["a", "h1"], ["a", "h2"], ["a", "h3"], ["h1", "x1"], ["h1", "x2"], ["h2", "y1"], ["h3", "z1"], ["x1", "w1"], ["w1", "v1"],
  ].map(([source, target]) => ({ id: `${source}->${target}`, source, target, data: {} }));
  const ids = new Set(["a", "h1", "h2", "h3", "x1", "x2", "y1", "z1", "w1", "v1"]);
  const parent = clusterTree("a", ids, [edges], degreeOf(edges));

  it.each([-1, 0, 1] as const)("is deterministic and finite for grow %i, one position per page", (grow) => {
    const out = layoutClusters("a", parent, grow);
    expect(layoutClusters("a", parent, grow)).toEqual(out);
    expect(Object.keys(out).sort()).toEqual([...ids].sort());
    for (const p of Object.values(out)) expect([p.x, p.y].every(finite)).toBe(true);
  });

  it("lays out an anchor with nothing around it", () => {
    const out = layoutClusters("a", new Map());
    expect(Object.keys(out)).toEqual(["a"]);
    expect(finite(out.a.x) && finite(out.a.y)).toBe(true);
  });
});

describe("hopField layoutField invariants", () => {
  const secs = sectors([6, 4, 1]);
  const names = secs.flatMap((s) => s.pageIds);
  const links = names.slice(1).map((t, i) => ({ source: names[i], target: t }));
  const box = { x: -400, y: -250, w: 800, h: 500 };
  const centres = new Map([[names[0], { x: 0, y: 0 }]]);
  const run = () => layoutField(hopsFrom(names[0], links), new Set(centres.keys()), box, secs, (id) => centres.get(id), names[0]);

  it("is deterministic with no NaN in any dot, arc or label", () => {
    const f = run();
    expect(run()).toEqual(f);
    expect(f.dots).toHaveLength(names.length);
    for (const d of f.dots) expect(finite(d.x) && finite(d.y)).toBe(true);
    expect(Object.values(f.circle).every((v) => typeof v !== "number" || finite(v))).toBe(true);
  });
});
