import type { Edge } from "@xyflow/react";

import type { WikiFlowNode } from "../WikiNode";
import { fitToCanvasShape, positionsOf } from "../wikiGraphLayout";
import type { AtlasSector } from "../../utils/atlas";
import { clusterTree, depthsOf, layoutClusters, skeletonOf } from "../../utils/clusterLayout";
import { growDir } from "../../utils/hopField";
import { applyDagreLayout, declutter, placeMissingNodes, type XY } from "../../utils/layout";
import type { LayoutMode, WikiEdgeData } from "../../types";

/**
 * The steps from layout mode to card positions, in the order WikiGraph runs them. Each picks
 * which algorithm (utils/layout, utils/clusterLayout) applies; none lays anything out itself.
 */

type Positions = Record<string, XY>;
type GraphEdge = Edge<WikiEdgeData>;

export interface Clusters {
  positions: Positions;
  /** Pairs (`a|b`) the cluster tree joins. */
  skeleton: Set<string>;
  depth: Map<string, number>;
}

/** Base positions for every page: UMAP, or dagre when UMAP is off or unavailable. Null on the atlas. */
export function basePositionsOf(a: {
  hasNodes: boolean;
  onAtlas: boolean;
  layout: LayoutMode;
  umapPositions: Positions | null;
  umapFailed: boolean;
  baseNodes: WikiFlowNode[];
  wikilinkEdges: GraphEdge[];
}): Positions | null {
  if (!a.hasNodes || a.onAtlas) return null;
  if (a.layout === "umap-semantic") {
    if (a.umapPositions) return placeMissingNodes(a.baseNodes, a.umapPositions, a.wikilinkEdges);
    if (!a.umapFailed) return null; // still loading: render nothing rather than a pile at (0,0)
    // UMAP unavailable on the server: fall back to the hierarchy layout.
  }
  return positionsOf(applyDagreLayout(a.baseNodes, a.wikilinkEdges));
}

/**
 * Semantic layout keeps its positions under a filter (fitView zooms to the subgraph);
 * hierarchy re-runs dagre on the subgraph so it reads as its own tree.
 */
export function subgraphPositionsOf(
  base: Positions | null,
  within: Set<string> | null,
  layout: LayoutMode,
  baseNodes: WikiFlowNode[],
  linkEdges: GraphEdge[],
): Positions | null {
  if (!base || !within || layout !== "dagre") return base;
  const sub = baseNodes.filter((n) => within.has(n.id));
  // Wikilinks first so they win the one-parent-per-node choice in applyDagreLayout.
  const subEdges = linkEdges.filter((e) => within.has(e.source) && within.has(e.target));
  return { ...base, ...positionsOf(applyDagreLayout(sub, subEdges)) };
}

/**
 * A page's level arranged by similarity was 25 cards with every link between them. It is laid
 * out as clusters instead: the page, its top related pages, and what each of those leads to.
 * "By links" still gives the top-down tree, so this is null there.
 */
export function clustersOf(a: {
  layout: LayoutMode;
  anchorId: string | null;
  rendered: Set<string> | null;
  wikilinkEdges: GraphEdge[];
  semanticEdges: GraphEdge[];
  degree: Map<string, number>;
  revealedFrom: Map<string, string>;
  sectors: AtlasSector[];
}): Clusters | null {
  const { anchorId, rendered } = a;
  if (a.layout !== "umap-semantic" || !anchorId || !rendered?.has(anchorId)) return null;
  const parent = clusterTree(anchorId, rendered, [a.wikilinkEdges, a.semanticEdges], a.degree, a.revealedFrom);
  return {
    positions: layoutClusters(anchorId, parent, growDir(a.sectors, anchorId)),
    skeleton: skeletonOf(parent),
    depth: depthsOf(anchorId, parent),
  };
}

/**
 * UMAP positions overlap where pages are similar: spread just the rendered cards. Dagre output
 * never overlaps, so a dagre-laid-out subgraph is left alone.
 */
export function placedPositionsOf(a: {
  positions: Positions | null;
  layout: LayoutMode;
  clusters: Clusters | null;
  rendered: Set<string> | null;
  baseNodes: WikiFlowNode[];
  scopeIds: Set<string> | null;
}): Positions | null {
  const { positions, clusters, scopeIds } = a;
  if (!positions || a.layout !== "umap-semantic") return positions;
  if (clusters) return { ...positions, ...clusters.positions };
  const spread = { ...positions, ...declutter(positions, a.rendered ?? a.baseNodes.map((n) => n.id)) };
  return scopeIds ? fitToCanvasShape(spread, scopeIds) : spread;
}

/** The rendered pages at their placed positions, each with its cluster depth when there is one. */
export function laidOutNodes(
  placed: Positions,
  baseNodes: WikiFlowNode[],
  rendered: Set<string> | null,
  depth: Map<string, number> | undefined,
): WikiFlowNode[] {
  return baseNodes
    .filter((n) => !rendered || rendered.has(n.id))
    .map((n) => ({
      ...n,
      position: placed[n.id] ?? n.position,
      data: depth ? { ...n.data, depth: depth.get(n.id) } : n.data,
    }));
}
