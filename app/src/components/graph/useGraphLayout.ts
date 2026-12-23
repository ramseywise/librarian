import { useEffect, useMemo, useState, type MutableRefObject } from "react";
import type { Edge } from "@xyflow/react";

import type { WikiFlowNode } from "../WikiNode";
import { layoutClusterField } from "../wikiGraphLayout";
import type { AtlasSector } from "../../utils/atlas";
import { withSideHandles } from "../../utils/clusterLayout";
import { withCourseGroups } from "../../utils/curriculum";
import {
  applyView,
  courseOrderEdges,
  moduleEdges,
  renderIds,
  termEdges,
  visibleEdges,
  type ViewState,
} from "../../utils/graphView";
import { hopsFrom } from "../../utils/hopField";
import type { XY } from "../../utils/layout";
import { COMMON_TERM } from "../../utils/neighbourRank";
import type { Theme } from "../../utils/theme";
import type { Curriculum, EdgeVisibility, Glossary, LayoutMode, WikiEdgeData } from "../../types";
import { basePositionsOf, clustersOf, laidOutNodes, placedPositionsOf, subgraphPositionsOf } from "./layoutSteps";

const NO_NODES: WikiFlowNode[] = [];
const NO_IDS = new Set<string>();

type GraphEdge = Edge<WikiEdgeData>;

interface LayoutInput {
  onAtlas: boolean;
  onAll: boolean;
  anchorId: string | null;
  hasNodes: boolean;
  connected: boolean;
  baseNodes: WikiFlowNode[];
  wikilinkEdges: GraphEdge[];
  semanticEdges: GraphEdge[];
  tagSharedEdges: GraphEdge[];
  umapPositions: Record<string, XY> | null;
  umapFailed: boolean;
  loadUmapPositions: () => unknown;
  linkEdges: GraphEdge[];
  degree: Map<string, number>;
  sectors: AtlasSector[];
  pageModules: Map<string, string[]>;
  filterIds: Set<string> | null;
  scopeIds: Set<string> | null;
  view: ViewState;
  revealed: Set<string>;
  revealedFrom: MutableRefObject<Map<string, string>>;
  edgeVis: EdgeVisibility;
  curriculum: Curriculum | null;
  glossary: Glossary | null;
  theme: Theme;
}

/**
 * From the layout mode to what React Flow draws: base positions (UMAP or dagre), the filter
 * subgraph on top, a page level's clusters and the field of points around them, then the
 * rendered nodes and edges.
 */
export function useGraphLayout(a: LayoutInput) {
  const { onAtlas, onAll, anchorId, hasNodes, baseNodes, wikilinkEdges, semanticEdges, degree, sectors } = a;
  const { umapPositions, umapFailed, loadUmapPositions, connected, linkEdges, filterIds, scopeIds, view } = a;
  const { revealed, revealedFrom, edgeVis, curriculum, glossary, theme, pageModules, tagSharedEdges } = a;
  const [layout, setLayout] = useState<LayoutMode>("umap-semantic");
  const loadingUmap = !onAtlas && layout === "umap-semantic" && hasNodes && !umapPositions && !umapFailed;

  // UMAP positions are fetched once, on first use; the hook caches them. `connected` retries a
  // request that failed while the server restarted, which would otherwise stick on the fallback.
  useEffect(() => {
    if (!onAtlas && layout === "umap-semantic" && hasNodes) void loadUmapPositions();
  }, [onAtlas, layout, hasNodes, connected, loadUmapPositions]);

  const baseLayout = useMemo(
    () => basePositionsOf({ hasNodes, onAtlas, layout, umapPositions, umapFailed, baseNodes, wikilinkEdges }),
    [hasNodes, onAtlas, layout, umapPositions, umapFailed, baseNodes, wikilinkEdges],
  );
  const positions = useMemo(
    () => subgraphPositionsOf(baseLayout, filterIds ?? scopeIds, layout, baseNodes, linkEdges),
    [baseLayout, filterIds, scopeIds, layout, baseNodes, linkEdges],
  );

  const rendered = useMemo(
    () => (onAtlas ? NO_IDS : renderIds(onAll && !filterIds, scopeIds ?? NO_IDS, revealed, view)),
    [onAtlas, onAll, filterIds, scopeIds, revealed, view],
  );

  const clusters = useMemo(
    () =>
      clustersOf({ layout, anchorId, rendered, wikilinkEdges, semanticEdges, degree, revealedFrom: revealedFrom.current, sectors }),
    [layout, anchorId, rendered, wikilinkEdges, semanticEdges, degree, revealedFrom, sectors],
  );
  const skeleton = clusters?.skeleton ?? null;
  const edgeView = useMemo<ViewState>(() => ({ ...view, skeleton }), [view, skeleton]);

  const placed = useMemo(
    () => placedPositionsOf({ positions, layout, clusters, rendered, baseNodes, scopeIds }),
    [positions, layout, clusters, rendered, baseNodes, scopeIds],
  );

  const depth = clusters?.depth;
  const pageNodes = useMemo(() => {
    if (!placed || onAtlas) return NO_NODES;
    return withCourseGroups(applyView(laidOutNodes(placed, baseNodes, rendered, depth), view), curriculum, theme);
  }, [placed, onAtlas, baseNodes, rendered, depth, view, curriculum, theme]);

  // Behind the clusters, the wiki around them: every page a point in a circle, sector by sector,
  // sized by how many links it is from the open page.
  const reach = useMemo(
    () => (clusters && anchorId ? hopsFrom(anchorId, wikilinkEdges) : null),
    [clusters, anchorId, wikilinkEdges],
  );
  const field = useMemo(() => {
    if (!clusters || !reach) return null;
    return layoutClusterField(clusters.positions, clusters.depth, reach, sectors, anchorId);
  }, [clusters, reach, sectors, anchorId]);

  const sameModule = useMemo(
    () => (edgeVis.module ? moduleEdges(pageNodes.map((n) => n.id), pageModules, degree) : []),
    [edgeVis.module, pageNodes, pageModules, degree],
  );
  const sharedTerm = useMemo(
    () => (edgeVis.term && glossary ? termEdges(pageNodes.map((n) => n.id), glossary.mentions, degree, COMMON_TERM) : []),
    [edgeVis.term, glossary, pageNodes, degree],
  );
  const notePages = useMemo(
    () => (curriculum?.courses ?? []).flatMap((c) => c.modules.map((m) => m.notes.map((n) => n.pageIds))),
    [curriculum],
  );
  const courseOrder = useMemo(
    () => (edgeVis["course-order"] ? courseOrderEdges(pageNodes.map((n) => n.id), notePages) : []),
    [edgeVis, pageNodes, notePages],
  );
  const edges = useMemo(() => {
    const shown = visibleEdges(
      {
        wikilink: wikilinkEdges,
        semantic: semanticEdges,
        tagShared: tagSharedEdges,
        module: sameModule,
        term: sharedTerm,
        courseOrder,
      },
      edgeVis,
      pageNodes,
      edgeView,
    );
    return clusters ? withSideHandles(shown, clusters.positions) : shown;
  }, [wikilinkEdges, semanticEdges, tagSharedEdges, sameModule, sharedTerm, courseOrder, edgeVis, pageNodes, edgeView, clusters]);

  return { layout, setLayout, loadingUmap, positions, placed, clusters, field, pageNodes, edges };
}
