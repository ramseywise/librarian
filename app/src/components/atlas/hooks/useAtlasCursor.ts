import { useCallback, useEffect, useRef, useState } from "react";
import type { Ring } from "../../../utils/atlas";
import { stepSectorFrom, stepSpikeFrom, type Cursor } from "../atlasCursor";

/**
 * The selection (`cursor`), the last thing pointed at (`peek`), and the keyboard that moves the
 * selection: arrows, Page Up/Down, Home/End, Escape. With nothing selected, a step starts from the peek.
 */
export function useAtlasCursor(ring: Ring) {
  const [cursor, setCursor] = useState<Cursor | null>(null);
  // It stays when the pointer leaves, so it can still be read in the column.
  const [peek, setPeek] = useState<Cursor | null>(null);
  const peekRef = useRef<Cursor | null>(null);
  peekRef.current = peek;

  const stepSpike = useCallback(
    (by: number) => {
      if (!ring.spikes.length) return;
      setCursor((sel) => stepSpikeFrom(ring, sel ?? peekRef.current, by));
    },
    [ring],
  );

  const stepSector = useCallback(
    (by: number) => {
      if (!ring.sectors.length) return;
      setCursor((sel) => stepSectorFrom(ring, sel ?? peekRef.current, by));
    },
    [ring],
  );

  const onKeyDown = useCallback(
    (e: React.KeyboardEvent) => {
      const keys: Record<string, () => void> = {
        ArrowRight: () => stepSpike(1),
        ArrowLeft: () => stepSpike(-1),
        ArrowDown: () => stepSector(1),
        ArrowUp: () => stepSector(-1),
        PageDown: () => stepSector(1),
        PageUp: () => stepSector(-1),
        Home: () => setCursor(ring.spikes.length ? { sector: 0, spike: 0 } : null),
        End: () => {
          const last = ring.spikes[ring.spikes.length - 1];
          if (last) setCursor({ sector: last.sector, spike: last.index });
        },
      };
      if (e.key === "Escape" && cursor) {
        e.preventDefault();
        setCursor(null);
        return;
      }
      const action = keys[e.key];
      if (!action) return;
      e.preventDefault();
      action();
    },
    [stepSpike, stepSector, ring, cursor],
  );

  // A ring from another grouping or wiki state: an index would point at another page.
  useEffect(() => {
    setCursor(null);
    setPeek(null);
  }, [ring]);

  return { cursor, setCursor, peek, setPeek, stepSpike, stepSector, onKeyDown };
}
