import type { Edge, Node } from "@xyflow/react";

import { sectorIdOf, type AtlasPage, type AtlasSector } from "../../utils/atlas";
import { isModuleFacet } from "../../utils/curriculum";
import { expandBridges, expandFrom, neighbours, pageNeighbourhood } from "../../utils/graphView";
import { RANK_WEIGHTS, rankedNeighbourhood, type rankGraph, type RankKind } from "../../utils/neighbourRank";
import { mapPath, MAX_CAP, PAGE_CAP, type Grouping, type MapView } from "../../utils/mapRoute";
import type { Area, EdgeVisibility, Facets, WikiEdgeData, WikiNodeData } from "../../types";

/**
 * Pure derivations behind WikiGraph: no React, so each can be tested on its own. The graph's
 * algorithms stay in utils/; these only decide which of them applies and with what.
 */

type GraphNode = Node<WikiNodeData>;
type GraphEdge = Edge<WikiEdgeData>;
type Ranking = ReturnType<typeof rankGraph>;

/** At or past this many pages in the filter, a global view carries little: the atlas is the way in. */
export const ALL_NODES_LIMIT = 1000;

/** What a focused level hands to React Flow, and how much more there is. */
export interface Scope {
  ids: Set<string>;
  total: number;
  hops?: number;
}

export interface RevealSources {
  nodeById: Map<string, GraphNode>;
  edgeVis: EdgeVisibility;
  wikilinkEdges: GraphEdge[];
  semanticEdges: GraphEdge[];
  pageModules: Map<string, string[]>;
  facets: Facets;
  domains: string[];
  degree: Map<string, number>;
}

/** What a click on `id` pulls in: a turn each from every connection that is switched on. */
export function revealedBy(id: string, s: RevealSources): string[] {
  const { nodeById, edgeVis, facets } = s;
  const dir = nodeById.get(id)?.data.domain[0];
  const found = expandFrom(
    id,
    {
      wikilink: edgeVis.wikilink ? s.wikilinkEdges : undefined,
      semantic: edgeVis.semantic ? s.semanticEdges : undefined,
      moduleMates: edgeVis.module
        ? (p) => (s.pageModules.get(p) ?? []).flatMap((m) => [...(facets.get(m) ?? [])])
        : undefined,
      // Across directories only, as the shared-tag layer draws them.
      tagMates: edgeVis["tag-shared"]
        ? (p) =>
            (nodeById.get(p)?.data.tags ?? [])
              .filter((t) => s.domains.includes(t))
              .flatMap((t) => [...(facets.get(`tag:${t}`) ?? [])])
              .filter((other) => nodeById.get(other)?.data.domain[0] !== dir)
        : undefined,
    },
    s.degree,
  );
  return found.length ? found : neighbours(id, s.wikilinkEdges, s.degree);
}

/** The ranking weights of the connection kinds that are switched on. */
export function rankWeightsOf(edgeVis: EdgeVisibility): Partial<Record<RankKind, number>> {
  const on: Record<RankKind, boolean> = {
    typed: edgeVis.wikilink,
    link: edgeVis.wikilink,
    module: edgeVis.module,
    // Course order runs between notes, so notes are in while either is on.
    note: edgeVis.module || edgeVis["course-order"],
    term: edgeVis.term,
    course: edgeVis["course-order"],
    similar: edgeVis.semantic,
  };
  return Object.fromEntries(Object.entries(RANK_WEIGHTS).filter(([k]) => on[k as RankKind]));
}

/** The pages a sector's or a page's level shows; null on the atlas and on "All nodes". */
export function scopeOf(a: {
  mapView: MapView;
  sector: AtlasSector | null;
  primaryIds: Set<string> | null;
  cap: number;
  knownPage: (id: string) => boolean;
  wikilinkEdges: GraphEdge[];
  degree: Map<string, number>;
  ranking: Ranking;
}): Scope | null {
  const { mapView, sector, primaryIds, cap } = a;
  if (mapView.level === "sector" && sector) {
    const ids = primaryIds ? sector.pageIds.filter((id) => primaryIds.has(id)) : sector.pageIds;
    return { ids: new Set(ids.slice(0, cap)), total: ids.length };
  }
  if (mapView.level === "page" && a.knownPage(mapView.page)) {
    // With every kind that reaches it switched off, fall back to its links by distance.
    if (!a.ranking.out.get(mapView.page)?.length) return pageNeighbourhood(mapView.page, a.wikilinkEdges, a.degree, cap);
    return rankedNeighbourhood(mapView.page, a.ranking, cap);
  }
  return null;
}

/** The filter subgraph, for "All nodes". A focused level has narrowed by the filter already. */
export function filterIdsOf(
  onAll: boolean,
  primaryIds: Set<string> | null,
  activeTags: Set<string>,
  linkEdges: GraphEdge[],
): Set<string> | null {
  if (!onAll || !primaryIds) return null;
  // A module is a precise ask, so it shows its own pages. Bridges turned one with 29 into 153.
  if ([...activeTags].some(isModuleFacet)) return primaryIds;
  return expandBridges(primaryIds, linkEdges);
}

/**
 * A link can outlive what it names: an unknown or private page, a retired sector, or an "All"
 * that the filter no longer makes small enough. While a filter named in the link is still
 * loading or not yet taken up, "All" is not judged.
 */
export function isStaleRoute(a: {
  mapView: MapView;
  sector: AtlasSector | null;
  knownPage: (id: string) => boolean;
  facetsPending: boolean;
  restoringTags: boolean;
  pagesInFilter: number;
}): boolean {
  const { mapView, sector } = a;
  return (
    (mapView.level === "sector" && !sector) ||
    (mapView.level === "page" && (!a.knownPage(mapView.page) || !sector)) ||
    (mapView.level === "all" && !a.facetsPending && !a.restoringTags && a.pagesInFilter >= ALL_NODES_LIMIT)
  );
}

/** The route of a page's own level, in the sector `grouping` puts it in. */
export function pageLevelPath(page: AtlasPage, grouping: Grouping, areas: Area[]): string {
  return mapPath({ level: "page", grouping, sector: sectorIdOf(page, grouping, areas), page: page.id, cap: PAGE_CAP });
}

/**
 * Arriving from a lesson highlights just that page, and a focused level then already marks it:
 * that one citation should not dim the neighbourhood the level exists to show.
 */
export function chatHighlightOf(highlightedPages: Set<string> | undefined, anchorId: string | null): Set<string> | undefined {
  return highlightedPages?.size === 1 && anchorId && highlightedPages.has(anchorId) ? undefined : highlightedPages;
}

export interface SimilarPage {
  id: string;
  title: string;
  score: number;
}

/** A page's most similar pages by embedding, best first; edges without a score are skipped. */
export function similarIndex(semanticEdges: GraphEdge[], titleOf: (id: string) => string): (id: string) => SimilarPage[] {
  const by = new Map<string, SimilarPage[]>();
  for (const e of semanticEdges) {
    const score = e.data?.score;
    if (score == null) continue;
    for (const [a, b] of [[e.source, e.target], [e.target, e.source]]) {
      const list = by.get(a) ?? [];
      list.push({ id: b, title: titleOf(b), score });
      by.set(a, list);
    }
  }
  for (const list of by.values()) list.sort((x, y) => y.score - x.score);
  return (id: string) => by.get(id) ?? [];
}

/** The connection line over the canvas. Before the socket opens the map runs on the atlas payload. */
export function statusTextOf(a: { connected: boolean; hasNodes: boolean; full: boolean; loadingUmap: boolean }): string {
  if (!a.connected) {
    if (!a.hasNodes) return "○ starting server…";
    return a.full ? "○ reconnecting…" : "● ready";
  }
  return a.loadingUmap ? "● computing layout…" : "● live";
}

/** The cap the level widens to next, or null when it already shows everything. */
export function nextCapOf(scope: Scope | null, cap: number): number | null {
  return scope && scope.total > cap ? Math.min(cap * 2, MAX_CAP, Math.max(scope.total, cap)) : null;
}

/** A sector's brief: a course area briefs on its first directory, a directory on itself. */
export function briefScopeOf(sector: AtlasSector | null, grouping: Grouping, areas: Area[]): string | undefined {
  if (!sector) return undefined;
  return grouping === "domain" ? areas.find((a) => a.id === sector.id)?.domains[0] ?? sector.id : sector.id;
}
