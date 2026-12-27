import { useEffect, type RefObject } from "react";
import { isNarrow } from "./useNarrow";

/**
 * On narrow screens the chat is a non-modal sheet over the right of the page (no backdrop; the
 * page beside it stays usable), so it takes focus but does not trap it. Escape acts on whatever
 * holds focus, so one press closes one thing:
 * - capture phase: focus inside the chat closes the chat and stops the event, so a popup
 *   elsewhere (graph menu) that happens to be open is left alone;
 * - bubble phase on window (after every document listener, whatever their mount order): close
 *   the chat unless an inner popup (navigation drawer, graph menu) already handled the key with
 *   preventDefault().
 * Beside the graph (wide screens) the chat is a persistent column; Escape leaves it.
 */
export function useChatPanelFocus(
  open: boolean,
  panelRef: RefObject<HTMLElement | null>,
  toggleRef: RefObject<HTMLElement | null>,
  close: () => void,
) {
  useEffect(() => {
    if (!open) return;
    if (isNarrow()) panelRef.current?.querySelector<HTMLElement>("textarea, input")?.focus();
    const closeAndRefocus = () => {
      close();
      toggleRef.current?.focus();
    };
    const onCapture = (e: KeyboardEvent) => {
      if (e.key !== "Escape" || !isNarrow()) return;
      if (!panelRef.current?.contains(document.activeElement)) return;
      e.preventDefault();
      e.stopPropagation();
      closeAndRefocus();
    };
    const onBubble = (e: KeyboardEvent) => {
      if (e.key !== "Escape" || e.defaultPrevented || !isNarrow()) return;
      closeAndRefocus();
    };
    window.addEventListener("keydown", onCapture, true);
    window.addEventListener("keydown", onBubble);
    return () => {
      window.removeEventListener("keydown", onCapture, true);
      window.removeEventListener("keydown", onBubble);
    };
  }, [open, panelRef, toggleRef, close]);
}
