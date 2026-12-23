import { useCallback, useMemo } from "react";
import type { Edge } from "@xyflow/react";

import type { AtlasPageInfo } from "../atlas/Atlas";
import type { WikiFlowNode } from "../WikiNode";
import { sectorsOf } from "../../utils/atlas";
import { facetPending, facetsOf, modulesOf, rankGroupsOf } from "../../utils/curriculum";
import { degreeOf, filterPrimaryIds } from "../../utils/graphView";
import { rankGraph } from "../../utils/neighbourRank";
import { DEFAULT_CAP } from "../../utils/mapRoute";
import type { Theme } from "../../utils/theme";
import type { Area, Curriculum, EdgeVisibility, Glossary, WikiEdgeData } from "../../types";
import type { MapViewState } from "./useGraphNavigation";
import { filterIdsOf, rankWeightsOf, revealedBy, scopeOf } from "./selectors";

interface ScopeInput {
  nav: MapViewState;
  baseNodes: WikiFlowNode[];
  wikilinkEdges: Edge<WikiEdgeData>[];
  semanticEdges: Edge<WikiEdgeData>[];
  domains: string[];
  areas: Area[];
  curriculum: Curriculum | null;
  glossary: Glossary | null;
  activeTags: Set<string>;
  edgeVis: EdgeVisibility;
  theme: Theme;
}

/**
 * Which pages are in play: the filter's facets, the atlas's sectors, the ranking a page's level
 * is chosen by, and the subset a focused level hands to React Flow.
 */
export function useGraphScope({
  nav,
  baseNodes,
  wikilinkEdges,
  semanticEdges,
  domains,
  areas,
  curriculum,
  glossary,
  activeTags,
  edgeVis,
  theme,
}: ScopeInput) {
  const { mapView, grouping, onAll } = nav;
  const facets = useMemo(() => facetsOf(curriculum, baseNodes, glossary, areas), [curriculum, baseNodes, glossary, areas]);
  const termTitle = useMemo(() => new Map((glossary?.terms ?? []).map((t) => [t.id, t.label])), [glossary]);
  /** Pages some lesson links; the atlas draws the rest faint. Null until the curriculum is in. */
  const taught = useMemo(() => (curriculum ? new Set(Object.keys(curriculum.primaryCourse)) : null), [curriculum]);
  const pageModules = useMemo(() => modulesOf(curriculum), [curriculum]);

  // Neighbourhoods expand over wikilinks, plus semantic edges while they're shown — never over
  // tag-shared edges, whose near-cliques pulled most of the graph into every click.
  const linkEdges = useMemo(
    () => (edgeVis.semantic ? [...wikilinkEdges, ...semanticEdges] : wikilinkEdges),
    [edgeVis.semantic, wikilinkEdges, semanticEdges],
  );
  const degree = useMemo(() => degreeOf(wikilinkEdges), [wikilinkEdges]);

  const nodeById = useMemo(() => new Map(baseNodes.map((n) => [n.id, n])), [baseNodes]);
  const reveal = useCallback(
    (id: string) =>
      revealedBy(id, { nodeById, edgeVis, wikilinkEdges, semanticEdges, pageModules, facets, domains, degree }),
    [nodeById, edgeVis, wikilinkEdges, semanticEdges, pageModules, facets, domains, degree],
  );

  const atlasPages = useMemo(
    () => baseNodes.map((n) => ({ id: n.id, domain: n.data.domain[0] ?? n.data.typeTag })),
    [baseNodes],
  );
  const sectors = useMemo(
    () => sectorsOf(atlasPages, degree, grouping, areas, theme),
    [atlasPages, degree, grouping, areas, theme],
  );
  const pageInfo = useMemo(
    () =>
      new Map<string, AtlasPageInfo>(
        baseNodes.map((n) => [
          n.id,
          { title: n.data.title, summary: n.data.summary, tags: n.data.tags, path: n.data.path, origins: n.data.origins, sourceCount: n.data.sourceCount },
        ]),
      ),
    [baseNodes],
  );
  const knownPage = useCallback((id: string) => pageInfo.has(id), [pageInfo]);
  const primaryIds = useMemo(() => filterPrimaryIds(baseNodes, activeTags, facets), [baseNodes, activeTags, facets]);
  const sectorId = mapView.level === "sector" || mapView.level === "page" ? mapView.sector : null;
  const sector = useMemo(() => sectors.find((s) => s.id === sectorId) ?? null, [sectors, sectorId]);
  const cap = mapView.level === "sector" || mapView.level === "page" ? mapView.cap : DEFAULT_CAP;

  // A page's level is ranked over every connection that is switched on (utils/neighbourRank), so
  // switching a kind off changes which pages it holds, not only which lines are drawn.
  const rankGroups = useMemo(() => {
    const { groups, readingOrder } = rankGroupsOf(curriculum, glossary);
    const known = groups.map((g) => ({ ...g, pages: g.pages.filter((p) => pageInfo.has(p)) }));
    return { groups: known, readingOrder };
  }, [curriculum, glossary, pageInfo]);
  const rankWeights = useMemo(() => rankWeightsOf(edgeVis), [edgeVis]);
  const ranking = useMemo(
    () => rankGraph({ links: wikilinkEdges, similar: semanticEdges, ...rankGroups, weights: rankWeights }),
    [wikilinkEdges, semanticEdges, rankGroups, rankWeights],
  );

  const scope = useMemo(
    () => scopeOf({ mapView, sector, primaryIds, cap, knownPage, wikilinkEdges, degree, ranking }),
    [mapView, sector, primaryIds, cap, knownPage, wikilinkEdges, degree, ranking],
  );

  const pagesInFilter = primaryIds?.size ?? baseNodes.length;
  const facetsPending = [...activeTags].some((t) => facetPending(t, curriculum, glossary));
  // The link names a filter the panel has not taken up yet.
  const restoringTags = mapView.level === "all" && mapView.tags.some((t) => !activeTags.has(t));

  const filterIds = useMemo(
    () => filterIdsOf(onAll, primaryIds, activeTags, linkEdges),
    [onAll, primaryIds, activeTags, linkEdges],
  );

  return {
    facets,
    termTitle,
    taught,
    pageModules,
    linkEdges,
    degree,
    reveal,
    atlasPages,
    sectors,
    pageInfo,
    knownPage,
    primaryIds,
    sector,
    cap,
    rankGroups,
    scope,
    pagesInFilter,
    facetsPending,
    restoringTags,
    filterIds,
  };
}
