import { useEffect, useRef, useState, type RefObject } from "react";
import { readFlag, writeFlag } from "../utils/storedFlag";
import { isNarrow } from "./useNarrow";

export const NAV_HIDDEN_KEY = "librarian:nav-hidden";

/**
 * The navigation. Narrow screens: a modal drawer behind the Menu button (Escape closes it and
 * returns focus to the button; the page behind goes inert; a route change or widening closes it).
 * Wide screens: a sidebar the same button slides away, which is remembered.
 */
export function useNavDrawer(route: string, mainRef: RefObject<HTMLElement | null>) {
  const [navOpen, setNavOpen] = useState(false);
  const [navHidden, setNavHidden] = useState(() => readFlag(NAV_HIDDEN_KEY));
  const navToggleRef = useRef<HTMLButtonElement>(null);

  const toggleNav = () => {
    if (isNarrow()) return setNavOpen((o) => !o);
    setNavHidden((h) => {
      writeFlag(NAV_HIDDEN_KEY, !h);
      return !h;
    });
  };

  // Picking a page from the navigation drawer closes it.
  useEffect(() => setNavOpen(false), [route]);
  useEffect(() => {
    if (!navOpen) return;
    document.querySelector<HTMLElement>("#app-sidenav a[href]")?.focus();
    // The drawer is modal (backdrop): keep Tab and screen readers out of the page behind it. Widening
    // past the drawer breakpoint turns it back into a sidebar, so close it then.
    const main = mainRef.current;
    if (main) main.inert = true;
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      e.preventDefault();
      setNavOpen(false);
      navToggleRef.current?.focus();
    };
    document.addEventListener("keydown", onKey);
    const wide = window.matchMedia?.("(min-width: 1100px)");
    const onWide = () => wide?.matches && setNavOpen(false);
    wide?.addEventListener("change", onWide);
    return () => {
      document.removeEventListener("keydown", onKey);
      if (main) main.inert = false;
      wide?.removeEventListener("change", onWide);
    };
  }, [navOpen, mainRef]);

  return { navOpen, setNavOpen, navHidden, toggleNav, navToggleRef };
}
