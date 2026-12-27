import { useCallback, useDeferredValue, useEffect, useMemo, useRef, useState } from "react";

import type { WikiFlowNode } from "../WikiNode";
import { searchMap } from "../../utils/glossary";
import type { ViewState } from "../../utils/graphView";
import type { Facets, Glossary, SelectedNode, WikiNodeData } from "../../types";
import { chatHighlightOf } from "./selectors";

interface SelectionInput {
  levelKey: string;
  hasNodes: boolean;
  anchorId: string | null;
  baseNodes: WikiFlowNode[];
  glossary: Glossary | null;
  activeTags: Set<string>;
  facets: Facets;
  filterIds: Set<string> | null;
  reveal: (id: string) => string[];
  highlightedPages?: Set<string>;
  selectedId: string | null;
  onNodeSelect?: (node: SelectedNode | null) => void;
}

/**
 * What the reader has picked out on a level: the clicked page and what its clicks revealed, the
 * map search, and the dimming and highlight those add up to (`view`).
 */
export function useGraphSelection({
  levelKey,
  hasNodes,
  anchorId,
  baseNodes,
  glossary,
  activeTags,
  facets,
  filterIds,
  reveal,
  highlightedPages,
  selectedId,
  onNodeSelect,
}: SelectionInput) {
  const [searchText, setSearchText] = useState("");
  const deferredSearch = useDeferredValue(searchText);
  /** Pages revealed by clicks since the level changed; they stay rendered. */
  const [revealed, setRevealed] = useState<Set<string>>(() => new Set());
  /** The page whose click revealed each of them: where the cluster layout hangs it. */
  const revealedFrom = useRef(new Map<string, string>());
  const [focusNodeId, setFocusNodeId] = useState<string | null>(null);

  // A new filter is a new view: drop the click focus so its neighbourhood doesn't linger
  // beside (and dim) the filter subgraph.
  useEffect(() => {
    setFocusNodeId(null);
  }, [activeTags]);

  // A new level starts clean, and a page's level opens that page's panel. Keyed on the level, not
  // on the node objects, so a graph update can't reopen a panel you closed. The cap is part of
  // no key: widening a view keeps what you clicked.
  const appliedLevel = useRef<string | null>(null);
  useEffect(() => {
    if (!hasNodes || appliedLevel.current === levelKey) return;
    appliedLevel.current = levelKey;
    setRevealed(new Set());
    revealedFrom.current = new Map();
    setFocusNodeId(null);
    setSearchText("");
    const node = anchorId ? baseNodes.find((n) => n.id === anchorId) : null;
    onNodeSelect?.(node ? { id: node.id, data: node.data } : null);
  }, [levelKey, hasNodes, anchorId, baseNodes, onNodeSelect]);

  const focusIds = useMemo(() => {
    if (!focusNodeId) return null;
    return new Set([focusNodeId, ...reveal(focusNodeId)]);
  }, [focusNodeId, reveal]);

  const search = useMemo(() => searchMap(deferredSearch, baseNodes, glossary), [deferredSearch, baseNodes, glossary]);
  const chatHighlight = useMemo(() => chatHighlightOf(highlightedPages, anchorId), [highlightedPages, anchorId]);

  const view = useMemo<ViewState>(
    () => ({
      chatHighlight,
      focusId: focusNodeId,
      focusIds,
      filterIds,
      activeTags,
      facets,
      anchorId,
      searchIds: search?.lit ?? null,
      openId: selectedId,
    }),
    [chatHighlight, focusNodeId, focusIds, filterIds, activeTags, facets, anchorId, search, selectedId],
  );

  // Clicking a node focuses it and keeps its neighbours on the canvas, so the graph can be
  // walked outward click by click. Clicking it again unfocuses.
  const focusOn = useCallback(
    (node: WikiFlowNode) => {
      setFocusNodeId((prev) => (prev === node.id ? null : node.id));
      const found = reveal(node.id);
      for (const id of found) if (!revealedFrom.current.has(id)) revealedFrom.current.set(id, node.id);
      setRevealed((prev) => {
        const next = new Set(prev);
        next.add(node.id);
        for (const id of found) next.add(id);
        return next.size === prev.size ? prev : next;
      });
      onNodeSelect?.({ id: node.id, data: node.data as WikiNodeData });
    },
    [onNodeSelect, reveal],
  );

  const resetRevealed = useCallback(() => {
    setRevealed(new Set());
    revealedFrom.current = new Map();
    setFocusNodeId(null);
  }, []);

  const clearSelection = useCallback(() => {
    setFocusNodeId(null);
    onNodeSelect?.(null);
  }, [onNodeSelect]);

  return {
    revealed,
    revealedFrom,
    searchText,
    setSearchText,
    search,
    view,
    focusOn,
    resetRevealed,
    clearSelection,
    /** The page clicked on a page's level, when it isn't that page: offered as the next level. */
    clickedPage: focusNodeId && focusNodeId !== anchorId ? focusNodeId : null,
  };
}
