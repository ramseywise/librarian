import { bandRadius, BANDS, type Ring, type RingGeometry, type SectorLabel } from "../../utils/atlas";
import { sectorSummary } from "./atlasText";

const BAND_LABEL_MIN = 14;

interface Props {
  width: number;
  height: number;
  g: RingGeometry;
  ring: Ring;
  labels: SectorLabel[];
  /** Per sector, how many of its pages no lesson links yet; null until the curriculum is in. */
  gaps: Map<string, number> | null;
  onSelect: (sector: number) => void;
  /** The sector a label is pointed at or focused, or null on leaving it. */
  onHover: (sector: number | null) => void;
}

/** The band scale at 12 o'clock and one focusable label per sector, drawn over the canvases. */
export function AtlasLabels({ width, height, g, ring, labels, gaps, onSelect, onHover }: Props) {
  return (
    <svg className="atlas-svg" width={width} height={height} aria-hidden={false} role="group" aria-label="Sectors">
      <g className="atlas-bands" aria-hidden="true">
        {BANDS.map((b, i) => {
          const r = bandRadius(g, i);
          // A small ring has no room for all five: keep the two ends of the scale.
          const tight = bandRadius(g, 1) - bandRadius(g, 0) < BAND_LABEL_MIN;
          if (tight && i !== 0 && i !== BANDS.length - 1) return null;
          return (
            <text key={b.label} x={g.cx} y={g.cy - r + 4} textAnchor="middle" className="atlas-band">
              {b.label}
            </text>
          );
        })}
      </g>
      {labels.map((l) => {
        const s = ring.sectors[l.sector];
        const dir = l.anchor === "start" ? 1 : -1;
        return (
          <g key={s.id}>
            <path
              className="atlas-leader"
              d={`M${l.from.x},${l.from.y} L${l.x - dir * 4},${l.y - 4}`}
              style={{ stroke: s.color }}
            />
            <g
              role="button"
              tabIndex={0}
              className="atlas-label"
              onClick={() => onSelect(l.sector)}
              onKeyDown={(e) => {
                if (e.key !== "Enter" && e.key !== " ") return;
                e.preventDefault();
                onSelect(l.sector);
              }}
              onPointerEnter={() => onHover(l.sector)}
              onPointerLeave={() => onHover(null)}
              onFocus={() => onHover(l.sector)}
              onBlur={() => onHover(null)}
            >
              <title>{sectorSummary(s, gaps?.get(s.id) ?? null)}</title>
              <text x={l.x} y={l.y} textAnchor={l.anchor}>
                {l.text} <tspan className="atlas-label-count">{l.count}</tspan>
              </text>
            </g>
          </g>
        );
      })}
    </svg>
  );
}
