import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import { useHashRoute } from "../../hooks/useHashRoute";
import type { AtlasPage, AtlasSector } from "../../utils/atlas";
import {
  ATLAS,
  DEFAULT_CAP,
  levelKey,
  mapPath,
  parentOf,
  parseMapRoute,
  replaceRoute,
  type Grouping,
  type MapView,
} from "../../utils/mapRoute";
import type { Area } from "../../types";
import { isStaleRoute, pageLevelPath } from "./selectors";

export interface MapViewState {
  navigate: (path: string) => void;
  /** The map route, or null under a route that isn't the map's (the courses tabs). */
  parsedView: MapView | null;
  mapView: MapView;
  onAtlas: boolean;
  onAll: boolean;
  grouping: Grouping;
  /** The page whose level this is. */
  anchorId: string | null;
  /** Names the level, not its cap: widening a view is the same level. */
  levelKey: string;
}

/**
 * The level of the map lives in the route. Under the courses tabs the graph stays mounted and
 * the route isn't a map route, so it keeps the level it had.
 */
export function useMapView(): MapViewState {
  const [route, navigate] = useHashRoute();
  const parsedView = useMemo(() => parseMapRoute(route), [route]);
  const [mapView, setMapView] = useState<MapView>(() => parsedView ?? ATLAS);
  if (parsedView && mapPath(parsedView) !== mapPath(mapView)) setMapView(parsedView);
  return {
    navigate,
    parsedView,
    mapView,
    onAtlas: mapView.level === "atlas",
    onAll: mapView.level === "all",
    grouping: mapView.level === "all" ? "domain" : mapView.grouping,
    anchorId: mapView.level === "page" ? mapView.page : null,
    levelKey: levelKey(mapView),
  };
}

type Focus = { sector: string; page?: string };

interface NavigationInput {
  nav: MapViewState;
  hasNodes: boolean;
  atlasPages: AtlasPage[];
  areas: Area[];
  sector: AtlasSector | null;
  knownPage: (id: string) => boolean;
  activeTags: Set<string>;
  onActiveTagsChange: (tags: Set<string>) => void;
  facetsPending: boolean;
  restoringTags: boolean;
  pagesInFilter: number;
  nextCap: number | null;
  focusPage?: string | null;
  onFocusApplied?: () => void;
}

/** Moves between levels, and keeps the route, the filter and the requested page in step. */
export function useGraphNavigation({
  nav,
  hasNodes,
  atlasPages,
  areas,
  sector,
  knownPage,
  activeTags,
  onActiveTagsChange,
  facetsPending,
  restoringTags,
  pagesInFilter,
  nextCap,
  focusPage,
  onFocusApplied,
}: NavigationInput) {
  const { navigate, parsedView, mapView, grouping, anchorId } = nav;

  // Nothing here says which ids exist, so a link to a retired one goes back to the atlas.
  useEffect(() => {
    if (!hasNodes || parsedView === null) return;
    if (isStaleRoute({ mapView, sector, knownPage, facetsPending, restoringTags, pagesInFilter })) replaceRoute("/");
  }, [hasNodes, parsedView, mapView, sector, knownPage, facetsPending, restoringTags, pagesInFilter]);

  // focusPage (arriving from a lesson, or a chat citation): go to that page's level.
  useEffect(() => {
    if (!focusPage || !hasNodes) return;
    const page = atlasPages.find((p) => p.id === focusPage);
    // An unknown or private page: drop the request rather than leave it pending, so it can't
    // fire later on an unrelated graph update.
    if (page) navigate(pageLevelPath(page, grouping, areas));
    onFocusApplied?.();
  }, [focusPage, hasNodes, atlasPages, grouping, areas, navigate, onFocusApplied]);

  // Coming back to the atlas, the camera eases out of where you were.
  const lastFocused = useRef<Focus | null>(null);
  const [enterFrom, setEnterFrom] = useState<Focus | null>(null);
  useEffect(() => {
    if (mapView.level === "sector") lastFocused.current = { sector: mapView.sector };
    else if (mapView.level === "page") lastFocused.current = { sector: mapView.sector, page: mapView.page };
    else if (mapView.level === "atlas") {
      setEnterFrom(lastFocused.current);
      lastFocused.current = null;
    }
  }, [mapView]);

  // "All nodes" keeps its filter in the link. A link that changed under us (first load, or a link
  // followed from a topic page) sets the filter; after that the link follows the panel.
  const tagsInLink = useRef<string | null>(null);
  useEffect(() => {
    if (mapView.level !== "all" || parsedView === null) {
      tagsInLink.current = null;
      return;
    }
    const linked = mapPath(mapView);
    if (tagsInLink.current !== linked) {
      tagsInLink.current = linked;
      if (mapView.tags.length > 0) {
        onActiveTagsChange(new Set(mapView.tags));
        return;
      }
    }
    const path = mapPath({ level: "all", tags: [...activeTags].sort() });
    if (path !== linked) {
      tagsInLink.current = path;
      replaceRoute(path);
    }
  }, [mapView, parsedView, activeTags, onActiveTagsChange]);

  const openPage = useCallback(
    (pageId: string) => {
      const page = atlasPages.find((p) => p.id === pageId);
      if (!page) return;
      navigate(pageLevelPath(page, grouping, areas));
    },
    [atlasPages, grouping, areas, navigate],
  );
  // For handlers that must not change identity when the pages do.
  const openPageRef = useRef(openPage);
  useEffect(() => {
    openPageRef.current = openPage;
  });

  const openSectorLevel = useCallback(
    (id: string) => navigate(mapPath({ level: "sector", grouping, sector: id, cap: DEFAULT_CAP })),
    [navigate, grouping],
  );
  const openAtlas = useCallback(() => navigate(mapPath({ level: "atlas", grouping })), [navigate, grouping]);
  const openAll = useCallback(
    () => navigate(mapPath({ level: "all", tags: [...activeTags].sort() })),
    [navigate, activeTags],
  );
  const expandCap = useCallback(() => {
    if (nextCap && (mapView.level === "sector" || mapView.level === "page")) {
      navigate(mapPath({ ...mapView, cap: nextCap }));
    }
  }, [nextCap, mapView, navigate]);
  const regroup = useCallback(
    (g: Grouping) => {
      if (g === grouping) return;
      // On a page's level the page stays open and only its clusters regroup.
      const page = anchorId ? atlasPages.find((p) => p.id === anchorId) : undefined;
      navigate(page ? pageLevelPath(page, g, areas) : mapPath({ level: "atlas", grouping: g }));
    },
    [grouping, anchorId, atlasPages, areas, navigate],
  );

  // Esc goes back one level. Not while typing; a popover handles its own Esc first.
  // The level comes from the address bar at the time of the press, not from the last render: a big
  // sector blocks the page while it lays out, and a press in that gap used to go "back" to the
  // level already in the URL, which swallowed the key and changed nothing.
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "Escape" || e.defaultPrevented) return;
      const here = parseMapRoute(window.location.hash.replace(/^#/, "") || "/");
      const to = here && parentOf(here);
      const target = e.target as HTMLElement | null;
      if (!to || target?.matches?.("input, textarea")) return;
      e.preventDefault();
      navigate(mapPath(to));
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [navigate]);

  return { enterFrom, openPage, openPageRef, openSectorLevel, openAtlas, openAll, expandCap, regroup };
}
