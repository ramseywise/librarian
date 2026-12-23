import { describe, expect, it } from "vitest";
import { layoutRing, polar, ringGeometry, sectorsOf, type AtlasPage } from "../../../utils/atlas";
import { FIELD_R, fieldScale, type AtlasField } from "../../../utils/atlasField";
import { hitAtlas, stepSectorFrom, stepSpikeFrom } from "../atlasCursor";

const pages: AtlasPage[] = [
  ...Array.from({ length: 3 }, (_, i) => ({ id: `a-${i}`, domain: "a" })),
  ...Array.from({ length: 2 }, (_, i) => ({ id: `b-${i}`, domain: "b" })),
  ...Array.from({ length: 2 }, (_, i) => ({ id: `c-${i}`, domain: "c" })),
];
const ring = layoutRing(sectorsOf(pages, new Map(), "wiki", []));

describe("stepSpikeFrom", () => {
  it("starts at the first page going forward and the last going back", () => {
    expect(stepSpikeFrom(ring, null, 1)).toEqual({ sector: 0, spike: 0 });
    expect(stepSpikeFrom(ring, null, -1)).toEqual({ sector: 2, spike: 6 });
  });

  it("steps page by page and wraps round the ring", () => {
    expect(stepSpikeFrom(ring, { sector: 0, spike: 2 }, 1)).toEqual({ sector: 1, spike: 3 });
    expect(stepSpikeFrom(ring, { sector: 2, spike: 6 }, 1)).toEqual({ sector: 0, spike: 0 });
    expect(stepSpikeFrom(ring, { sector: 0, spike: 0 }, -1)).toEqual({ sector: 2, spike: 6 });
  });

  it("from a whole sector, enters its first page or the previous sector's last", () => {
    expect(stepSpikeFrom(ring, { sector: 1, spike: null }, 1)).toEqual({ sector: 1, spike: 3 });
    expect(stepSpikeFrom(ring, { sector: 1, spike: null }, -1)).toEqual({ sector: 0, spike: 2 });
    expect(stepSpikeFrom(ring, { sector: 0, spike: null }, -1)).toEqual({ sector: 2, spike: 6 });
  });
});

describe("stepSectorFrom", () => {
  it("starts at the first sector going forward and the last going back", () => {
    expect(stepSectorFrom(ring, null, 1)).toEqual({ sector: 0, spike: null });
    expect(stepSectorFrom(ring, null, -1)).toEqual({ sector: 2, spike: null });
  });

  it("steps from a page's sector, wrapping, and selects the whole sector", () => {
    expect(stepSectorFrom(ring, { sector: 0, spike: 1 }, 1)).toEqual({ sector: 1, spike: null });
    expect(stepSectorFrom(ring, { sector: 2, spike: null }, 1)).toEqual({ sector: 0, spike: null });
    expect(stepSectorFrom(ring, { sector: 0, spike: null }, -1)).toEqual({ sector: 2, spike: null });
  });
});

describe("hitAtlas", () => {
  const g = ringGeometry(1000, 800, { left: 0, top: 0, bottom: 0, labelWidth: 100 });
  // One dot per page, all on the centre line, the third one at the centre.
  const n = ring.spikes.length;
  const field = {
    x: Float64Array.from({ length: n }, (_, i) => (i - 2) * 200),
    y: new Float64Array(n),
    r: new Float64Array(n).fill(20),
  } as unknown as AtlasField;
  const scene = { ring, g, field, structure: true };

  it("finds a spike on the rim", () => {
    const s = ring.spikes[4];
    const at = polar(g, s.angle, (g.inner + g.outer) / 2);
    expect(hitAtlas(scene, at.x, at.y, 1)).toEqual({ kind: "spike", spike: s });
  });

  it("finds a sector on its arc outside the rim", () => {
    const at = polar(g, ring.arcs[1].mid, g.outer + 10);
    expect(hitAtlas(scene, at.x, at.y, 1)).toEqual({ kind: "sector", sector: 1 });
  });

  it("finds a dot in the field inside the rim", () => {
    expect(hitAtlas(scene, g.cx, g.cy, 1)).toEqual({ kind: "spike", spike: ring.spikes[2] });
    const k = fieldScale(g);
    expect(hitAtlas(scene, g.cx + 200 * k, g.cy, 1)).toEqual({ kind: "spike", spike: ring.spikes[3] });
  });

  it("misses the field while the spikes morph, and without one", () => {
    expect(hitAtlas({ ...scene, structure: false }, g.cx, g.cy, 1)).toBeNull();
    expect(hitAtlas({ ...scene, field: null }, g.cx, g.cy, 1)).toBeNull();
  });

  it("misses empty space between the dots", () => {
    const k = fieldScale(g);
    expect(hitAtlas(scene, g.cx + 100 * k, g.cy + 0.5 * FIELD_R * k, 1)).toBeNull();
  });
});
