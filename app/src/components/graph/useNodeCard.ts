import { useCallback, useMemo } from "react";
import type { Edge } from "@xyflow/react";

import type { AtlasPageInfo } from "../atlas/Atlas";
import type { NodeCard } from "../nodeCard";
import { relatedGroups } from "../../utils/graphView";
import { whyLinked, type RankGroup } from "../../utils/neighbourRank";
import type { MapView } from "../../utils/mapRoute";
import type { SelectedNode, WikiEdgeData } from "../../types";
import { similarIndex } from "./selectors";

const NO_CITED = new Set<string>();

interface NodeCardInput {
  mapView: MapView;
  pageInfo: Map<string, AtlasPageInfo>;
  wikilinkEdges: Edge<WikiEdgeData>[];
  semanticEdges: Edge<WikiEdgeData>[];
  degree: Map<string, number>;
  rankGroups: { groups: RankGroup[]; readingOrder: string[][] };
  termTitle: Map<string, string>;
  highlightedPages?: Set<string>;
  lastQuery: string;
  activePageTags?: Set<string>;
  openPage: (pageId: string) => void;
  onNodeSelect?: (node: SelectedNode | null) => void;
  onTagClick?: (tag: string) => void;
  onOpenLesson?: (lessonId: string) => void;
}

/**
 * What a page's card shows and does, wherever it is read: open on the canvas, in the Reading
 * slot, or on the atlas. Its related pages are the page's wikilinks by kind of link.
 */
export function useNodeCard({
  mapView,
  pageInfo,
  wikilinkEdges,
  semanticEdges,
  degree,
  rankGroups,
  termTitle,
  highlightedPages,
  lastQuery,
  activePageTags,
  openPage,
  onNodeSelect,
  onTagClick,
  onOpenLesson,
}: NodeCardInput) {
  const titleOf = useCallback((id: string) => pageInfo.get(id)?.title ?? id, [pageInfo]);

  // Empty until the semantic edges load.
  const similarOf = useMemo(
    () => similarIndex(semanticEdges, (id) => pageInfo.get(id)?.title ?? id),
    [semanticEdges, pageInfo],
  );

  const closeCard = useCallback(() => onNodeSelect?.(null), [onNodeSelect]);
  const nodeCard = useMemo<NodeCard>(
    () => ({
      related: (id) =>
        relatedGroups(id, wikilinkEdges, degree).map((g) => ({
          label: g.label,
          pages: g.ids.map((p) => ({ id: p, title: pageInfo.get(p)?.title ?? p })),
          more: g.more,
        })),
      why:
        mapView.level === "page"
          ? (id) =>
              id === mapView.page
                ? []
                : whyLinked(mapView.page, id, { links: wikilinkEdges, similar: semanticEdges, ...rankGroups }, (t) => termTitle.get(t) ?? t)
          : undefined,
      cited: highlightedPages ?? NO_CITED,
      lastQuery,
      activeTags: activePageTags,
      onClose: closeCard,
      onOpenPage: openPage,
      onTagClick,
      onOpenLesson,
    }),
    [wikilinkEdges, semanticEdges, degree, pageInfo, mapView, rankGroups, termTitle, highlightedPages, lastQuery, activePageTags, closeCard, openPage, onTagClick, onOpenLesson],
  );

  return { nodeCard, similarOf, titleOf };
}
