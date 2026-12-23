import { useCallback, useMemo, useState } from "react";
import { createPortal } from "react-dom";
import { ReactFlow, Background, Controls, ReactFlowProvider, BackgroundVariant } from "@xyflow/react";
import "@xyflow/react/dist/style.css";

import { Atlas } from "./atlas/Atlas";
import { ClusterInset } from "./ClusterInset";
import { HopField } from "./HopField";
import { MapBar } from "./MapBar";
import { MapSearch } from "./MapSearch";
import { WikiNode, type WikiFlowNode } from "./WikiNode";
import { NodeCardContext } from "./nodeCard";
import { FiltersPanel } from "./TagFilterPanel";
import { MapControls } from "./MapControls";
import { ConnectChips } from "./EdgeTogglePanel";
import { fitPadding } from "./wikiGraphLayout";
import { ResourceNotice } from "./ResourceNotice";
import { ReadingCard } from "./graph/ReadingCard";
import { ALL_NODES_LIMIT, briefScopeOf, nextCapOf, statusTextOf } from "./graph/selectors";
import { useGraphLayout } from "./graph/useGraphLayout";
import { useGraphNavigation, useMapView } from "./graph/useGraphNavigation";
import { useGraphScope } from "./graph/useGraphScope";
import { useGraphSelection } from "./graph/useGraphSelection";
import { useGraphViewport } from "./graph/useGraphViewport";
import { useNodeCard } from "./graph/useNodeCard";
import { useSemanticLoad } from "./graph/useSemanticLoad";
import { useCurriculum } from "../hooks/useCurriculum";
import { useGlossary } from "../hooks/useGlossary";
import { useWikiData } from "../hooks/useWikiData";
import { useTheme } from "../hooks/useTheme";
import { topicColor } from "../theme/domains";
import "./graph.css";
import "./filter.css";
import "../theme/atlas.css";
import type { EdgeVisibility, SelectedNode } from "../types";

const NODE_TYPES = { wikiNode: WikiNode };

interface WikiGraphProps {
  /** The slot under the chat, for the clusters in view and the map's controls. Without one they sit in the map's corner. */
  dock?: HTMLElement | null;
  /**
   * The side column's Reading slot. Given one, the selected page's card is read there and nodes
   * on the canvas stay compact; without one the node opens into its card in place.
   */
  reading?: HTMLElement | null;
  highlightedPages?: Set<string>;
  /** Wiki page to pan/zoom to — set when arriving from a course lesson's concept link. */
  focusPage?: string | null;
  onNodeSelect?: (node: SelectedNode | null) => void;
  /** The selected page: its node is drawn as an open card. */
  selectedId?: string | null;
  /** The question the last chat answer was for, named on the card of a page it cited. */
  lastQuery?: string;
  /** A tag on an open card toggles its filter; `activePageTags` are the ones switched on. */
  onTagClick?: (tag: string) => void;
  activePageTags?: Set<string>;
  onOpenLesson?: (lessonId: string) => void;
  /** Called once `focusPage` has been applied (node found, view fitted, node selected). */
  onFocusApplied?: () => void;
  onBrief?: (domain: string) => void;
  activeTags: Set<string>;
  onActiveTagsChange: (tags: Set<string>) => void;
}

function WikiGraphInner({
  highlightedPages,
  focusPage,
  onNodeSelect,
  selectedId = null,
  lastQuery = "",
  onTagClick,
  activePageTags,
  onOpenLesson,
  onFocusApplied,
  dock,
  reading = null,
  onBrief,
  activeTags,
  onActiveTagsChange,
}: WikiGraphProps) {
  // Semantic edges arrive in the background after first paint. Tag-shared stays off until asked
  // for: deriving them is ~42k pairs, and under a large filter they were most of the edge count.
  // Shared terms start off too: a term star per glossary term is a lot of lines on a page's level.
  // Same module and course order start off: the dock offers links against similarity only, and the
  // course's own ties are in the focused map's Map popover.
  const [edgeVis, setEdgeVis] = useState<EdgeVisibility>({
    wikilink: true,
    semantic: true,
    module: false,
    term: false,
    "course-order": false,
    "tag-shared": false,
  });
  const nav = useMapView();
  const { mapView, onAtlas, onAll, grouping, anchorId } = nav;
  const {
    baseNodes,
    wikilinkEdges,
    domains,
    areas,
    tagSharedEdges,
    semanticEdges,
    fetchSemanticEdges,
    umapPositions,
    umapFailed,
    loadUmapPositions,
    connected,
    full,
    error: mapError,
    retry: retryMap,
  } = useWikiData({ tagShared: edgeVis["tag-shared"], live: !onAtlas });

  const hasNodes = baseNodes.length > 0;
  const theme = useTheme();
  const { data: curriculum, error: curriculumError, retry: retryCurriculum } = useCurriculum(baseNodes, hasNodes);
  const { data: glossary, error: glossaryError, retry: retryGlossary } = useGlossary(baseNodes, hasNodes);

  const {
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
  } = useGraphScope({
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
  });
  const scopeIds = scope?.ids ?? null;
  const nextCap = nextCapOf(scope, cap);

  const { enterFrom, openPage, openPageRef, openSectorLevel, openAtlas, openAll, expandCap, regroup } =
    useGraphNavigation({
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
    });

  const { revealed, revealedFrom, searchText, setSearchText, search, view, focusOn, resetRevealed, clearSelection, clickedPage } =
    useGraphSelection({
      levelKey: nav.levelKey,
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
    });

  const { layout, setLayout, loadingUmap, positions, placed, clusters, field, pageNodes, edges } = useGraphLayout({
    onAtlas,
    onAll,
    anchorId,
    hasNodes,
    connected,
    baseNodes,
    wikilinkEdges,
    semanticEdges,
    tagSharedEdges,
    umapPositions,
    umapFailed,
    loadUmapPositions,
    linkEdges,
    degree,
    sectors,
    pageModules,
    filterIds,
    scopeIds,
    view,
    revealed,
    revealedFrom,
    edgeVis,
    curriculum,
    glossary,
    theme,
  });

  const { nodes, onNodesChange, canvasRef, focusSector, pickSector, moving } = useGraphViewport({
    pageNodes,
    positions,
    placed,
    filterIds,
    scopeIds,
    onAll,
    field,
    levelKey: nav.levelKey,
    anchorId,
  });
  const hasRenderedNodes = nodes.length > 0;

  const { loadingSemantic, loadSemantic } = useSemanticLoad({
    fetchSemanticEdges,
    hasSemanticEdges: semanticEdges.length > 0,
    hasRenderedNodes,
    onAtlas,
    hasNodes,
    connected,
    shown: edgeVis.semantic,
  });

  const { nodeCard, similarOf, titleOf } = useNodeCard({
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
  });

  // In a clustered level a click walks instead: the clicked page becomes the middle, with its own
  // clusters around it.
  const clustered = clusters !== null;
  const handleNodeClick = useCallback(
    (_: React.MouseEvent, node: WikiFlowNode) => {
      if (clustered && node.id !== anchorId) return openPageRef.current(node.id);
      focusOn(node);
    },
    [focusOn, clustered, anchorId, openPageRef],
  );
  const handleNodeDoubleClick = useCallback(
    (_: React.MouseEvent, node: WikiFlowNode) => openPage(node.id),
    [openPage],
  );

  const miniMapColor = useCallback(
    (n: WikiFlowNode) => n.data.groupColor ?? topicColor(n.data.domain[0], n.data.topicIndex, n.data.topicCount, theme),
    [theme],
  );

  const ready = connected || (hasNodes && !full);
  const statusText = statusTextOf({ connected, hasNodes, full, loadingUmap });

  const pageCount = nodes.length;
  const shownIds = useMemo(() => pageNodes.map((n) => n.id), [pageNodes]);
  const atlasLit = useMemo(() => {
    if (search) return search.lit;
    return highlightedPages?.size ? highlightedPages : null;
  }, [search, highlightedPages]);
  const shownCount = scope?.ids.size ?? 0;
  const revealedExtra = scope ? [...revealed].filter((id) => !scope.ids.has(id)).length : 0;
  const briefScope = briefScopeOf(sector, grouping, areas);
  const allNodesAllowed = pagesInFilter < ALL_NODES_LIMIT;

  // Offered only when the filter is small enough to draw; a disabled button is just noise.
  const allNodes = !onAll && allNodesAllowed && (
    <div className="seg">
      <button
        type="button"
        className="seg-btn"
        onClick={openAll}
        title="Every page under the current filter on one canvas"
      >
        {`All nodes (${pagesInFilter.toLocaleString("en-US")})`}
      </button>
    </div>
  );

  // Connections, arrangement and the minimap act on the page canvas. The atlas draws no lines, so
  // the bar has no Map popover there rather than disabled controls.
  const mapControls = !onAtlas && (
    <MapControls
      edgeVis={edgeVis}
      onEdgeVis={setEdgeVis}
      onLoadSemantic={loadSemantic}
      loadingSemantic={loadingSemantic}
      layout={layout}
      onLayout={setLayout}
      loadingUmap={loadingUmap}
      umapFailed={umapFailed}
      miniMapColor={miniMapColor}
      withEdges={!dock}
    />
  );
  // Under the chat the connections are two chips (Links, Similar) pinned under the filters, on every level. The
  // atlas draws no lines, so there they stay in place but disabled, saying where lines are drawn.
  const connections = dock && (
    <ConnectChips
      visibility={edgeVis}
      onChange={setEdgeVis}
      onLoadSemantic={loadSemantic}
      loadingSemanticEdges={loadingSemantic}
      inactive={onAtlas ? "Open a sector to draw lines" : undefined}
    />
  );
  // Under the chat the bar is the map's controls only, below the clusters in view.
  const bar = hasNodes && (
    <MapBar
      controlsOnly={!!dock}
      view={mapView}
      sectorLabel={sector?.label}
      pageTitle={anchorId ? pageInfo.get(anchorId)?.title : undefined}
      shown={scope ? shownCount : onAll ? pageCount : undefined}
      total={scope ? scope.total : onAll ? baseNodes.length : undefined}
      hops={scope?.hops}
      revealedExtra={revealedExtra}
      onResetRevealed={resetRevealed}
      nextCap={nextCap}
      onExpand={expandCap}
      refocus={clickedPage ? { title: `Focus on ${pageInfo.get(clickedPage)?.title ?? clickedPage}`, onClick: () => openPage(clickedPage) } : null}
      onGrouping={regroup}
      search={<MapSearch value={searchText} onChange={setSearchText} result={search} onOpenPage={openPage} />}
      filters={
        <FiltersPanel
          areas={areas}
          curriculum={curriculum}
          glossary={glossary}
          facets={facets}
          activeTags={activeTags}
          onChange={onActiveTagsChange}
          onBrief={onBrief}
          grouping={grouping}
        />
      }
      activeCount={activeTags.size}
      map={mapControls || undefined}
      connections={connections || undefined}
      onBriefSector={briefScope && onBrief ? () => onBrief(briefScope) : undefined}
      extra={allNodes || undefined}
    />
  );
  const readNode = reading && !onAtlas && selectedId ? baseNodes.find((n) => n.id === selectedId) : undefined;
  const inset = !onAtlas && (
    <ClusterInset
      sectors={sectors}
      pageIds={shownIds}
      anchorId={anchorId}
      onOpenSector={openSectorLevel}
      onOpenAtlas={openAtlas}
      around={field ? { near: field.near, far: field.far, beyond: field.beyond } : undefined}
    />
  );
  return (
    <div className="graph-root">
      <div ref={canvasRef} className={`graph-canvas${moving ? " is-moving" : ""}`}>
        {/* Connection status, shown only while it is not the normal live state */}
        {statusText !== "● live" && statusText !== "● ready" && (
          <div className={`graph-status ${ready ? "graph-status--live" : "graph-status--offline"}`}>{statusText}</div>
        )}

        {(mapError || curriculumError || glossaryError) && (
          <div className="graph-notices">
            {mapError && <ResourceNotice what="The map" error={mapError} onRetry={retryMap} />}
            {curriculumError && <ResourceNotice what="The course filters" error={curriculumError} onRetry={retryCurriculum} />}
            {glossaryError && <ResourceNotice what="The term filters" error={glossaryError} onRetry={retryGlossary} />}
          </div>
        )}

        {onAtlas ? (
          hasNodes && (
            <Atlas
              sectors={sectors}
              grouping={grouping}
              info={pageInfo}
              degree={degree}
              totalLinks={wikilinkEdges.length}
              matches={primaryIds}
              lit={atlasLit}
              taught={taught}
              related={nodeCard.related}
              similar={similarOf}
              activeTags={activePageTags}
              onTagClick={onTagClick}
              enterFrom={enterFrom}
              reading={reading}
              links={wikilinkEdges}
            />
          )
        ) : (
          <NodeCardContext.Provider value={reading ? null : nodeCard}>
          <ReactFlow
            className="map-fade-in"
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            nodeTypes={NODE_TYPES}
            onNodeClick={handleNodeClick}
            onNodeDoubleClick={handleNodeDoubleClick}
            onPaneClick={clearSelection}
            fitView
            fitViewOptions={{ padding: fitPadding(0.15) }}
            onlyRenderVisibleElements
            minZoom={0.1}
            maxZoom={3}
            proOptions={{ hideAttribution: true }}
          >
            <Background variant={BackgroundVariant.Dots} color="var(--border)" gap={20} />
            <Controls className="graph-flow-controls" />
            {field && <HopField field={field} titleOf={titleOf} onOpenPage={openPage} focus={focusSector} onPickSector={pickSector} showLinks={edgeVis.wikilink} />}
          </ReactFlow>
          </NodeCardContext.Provider>
        )}

        <div className="map-corner">
          {!dock && inset}
          {!dock && bar}
        </div>
        {reading && !onAtlas && createPortal(<ReadingCard node={readNode} card={nodeCard} />, reading)}
        {dock &&
          createPortal(
            <>
              {inset}
              {bar}
            </>,
            dock,
          )}
      </div>
    </div>
  );
}

export function WikiGraph(props: WikiGraphProps) {
  return (
    <ReactFlowProvider>
      <WikiGraphInner {...props} />
    </ReactFlowProvider>
  );
}
