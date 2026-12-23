import { hitTest, type Ring, type RingGeometry, type RingHit } from "../../utils/atlas";
import { fieldHit, type AtlasField } from "../../utils/atlasField";

export interface Cursor {
  sector: number;
  /** A spike's ring index, or null when the whole sector is selected. */
  spike: number | null;
}

/**
 * The page `by` steps on from `from`, wrapping round the ring. From a whole sector, the first
 * step forward lands on its first page and the first step back on the previous sector's last.
 * The ring must have at least one spike.
 */
export function stepSpikeFrom(ring: Ring, from: Cursor | null, by: number): Cursor {
  const count = ring.spikes.length;
  const at =
    from?.spike ??
    (from
      ? ring.sectors.slice(0, from.sector).reduce((n, s) => n + s.pageIds.length, 0) - (by > 0 ? 1 : 0)
      : by > 0
        ? -1
        : 0);
  const next = (at + by + count) % count;
  return { sector: ring.spikes[next].sector, spike: next };
}

/** The sector `by` steps on from `from`, wrapping; with nothing yet, the first or the last. The ring must have a sector. */
export function stepSectorFrom(ring: Ring, from: Cursor | null, by: number): Cursor {
  const count = ring.sectors.length;
  return { sector: from ? (from.sector + by + count) % count : by > 0 ? 0 : count - 1, spike: null };
}

export interface HitScene {
  ring: Ring;
  g: RingGeometry;
  field: AtlasField | null;
  /** False while spikes morph: the field's dots are not drawn, so they can't be hit. */
  structure: boolean;
}

/** What is under a point in ring coordinates: the rim first (spikes, arcs), then the field of dots inside it. */
export function hitAtlas(scene: HitScene, x: number, y: number, viewK: number): RingHit {
  const { ring, g, field } = scene;
  const hit = hitTest(ring, g, x, y);
  if (hit || !field || !scene.structure) return hit;
  if (Math.hypot(x - g.cx, y - g.cy) >= g.inner - 8) return null;
  const i = fieldHit(field, g, x, y, 4 / viewK);
  const spike = i == null ? null : ring.spikes[i];
  return spike ? { kind: "spike", spike } : null;
}
