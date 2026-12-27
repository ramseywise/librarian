import { useEffect, useState } from "react";

/** Below this width the chat panel overlays the main area instead of sitting beside it.
 *  Keep in sync with the 1099px media queries in theme/ui.css. */
export const NARROW_QUERY = "(max-width: 1099px)";

export const isNarrow = () =>
  typeof window !== "undefined" && typeof window.matchMedia === "function" && window.matchMedia(NARROW_QUERY).matches;

export function useNarrow(): boolean {
  const [narrow, setNarrow] = useState(isNarrow);
  useEffect(() => {
    const mq = typeof window.matchMedia === "function" ? window.matchMedia(NARROW_QUERY) : null;
    const onChange = () => setNarrow(isNarrow());
    mq?.addEventListener?.("change", onChange);
    return () => mq?.removeEventListener?.("change", onChange);
  }, []);
  return narrow;
}
