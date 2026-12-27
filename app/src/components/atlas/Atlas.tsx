import { useCallback, useLayoutEffect, useMemo, useRef, useState } from "react";
import { createPortal } from "react-dom";
import "../filter.css";
import { layoutLabels, layoutRing, ringGeometry, type AtlasSector, type Spike } from "../../utils/atlas";
import { layoutField, type FieldLink } from "../../utils/atlasField";
import type { Grouping } from "../../utils/mapRoute";
import type { RelatedPages } from "../NodeDetailPanel";
import { AtlasLabels } from "./AtlasLabels";
import { AtlasList } from "./AtlasList";
import { AtlasPageDetail } from "./AtlasPageDetail";
import type { Cursor } from "./atlasCursor";
import { insetsFor } from "./atlasFrames";
import { gapText, type AtlasPageInfo } from "./atlasText";
import { TOOLTIP_W } from "./atlasTip";
import { useAtlasAnimation } from "./hooks/useAtlasAnimation";
import { useAtlasCursor } from "./hooks/useAtlasCursor";
import { useAtlasPaint } from "./hooks/useAtlasPaint";
import { useAtlasPointer } from "./hooks/useAtlasPointer";
import { useAtlasStage } from "./hooks/useAtlasStage";
import { useAtlasView } from "./hooks/useAtlasView";

export type { AtlasPageInfo } from "./atlasText";

interface Props {
  sectors: AtlasSector[];
  grouping: Grouping;
  info: Map<string, AtlasPageInfo>;
  degree: Map<string, number>;
  totalLinks: number;
  /** Pages the filter selects (others dim); null without a filter. */
  matches: Set<string> | null;
  /** Pages lit by search or chat; null when nothing is. */
  lit: Set<string> | null;
  /** Pages some lesson links; the rest draw faint as course gaps. Null until the curriculum arrives. */
  taught: Set<string> | null;
  /** Where the map is coming back from: the camera eases out of it. */
  enterFrom: { sector: string; page?: string } | null;
  /**
   * The side column's Reading slot. Given one, the page or sector under the pointer (or the
   * keyboard cursor) is read there in full, and the hole keeps only a few large words.
   */
  reading?: HTMLElement | null;
  /** Wikilinks between pages: they place the inner field's dots and are drawn on selecting one. */
  links?: FieldLink[];
  /** A page's links grouped by kind of link; without it the card lists them in one group. */
  related?: (pageId: string) => RelatedPages[];
  /** A tag on the card toggles its filter; `activeTags` are the ones on. */
  onTagClick?: (tag: string) => void;
  activeTags?: Set<string>;
  /** A page's most similar pages by embedding, best first. Without it the card lists none. */
  similar?: (pageId: string) => SimilarPage[];
}

export interface SimilarPage {
  id: string;
  title: string;
  score: number;
}

const NO_LINKS: FieldLink[] = [];
/** How many of a page's neighbours the card and column list by name. */
const NEIGHBOUR_LIST = 12;
/** The link groups the card shows, and how many pages each lists before "+n more". */
const CARD_GROUPS = ["Builds on", "Leads to", "Examples", "Related", "Disagrees with", "Superseded by", "Replaces"];
const CARD_GROUP_CAP = 3;
/** How many similar pages the card lists and the map draws. */
const SIMILAR_CAP = 3;

export function Atlas({
  sectors,
  grouping,
  info,
  degree,
  totalLinks,
  matches,
  lit,
  taught,
  enterFrom,
  reading = null,
  links = NO_LINKS,
  related,
  onTagClick,
  activeTags,
  similar,
}: Props) {
  const stageRef = useRef<HTMLDivElement>(null);
  const tipRef = useRef<HTMLDivElement>(null);
  const { size, rect } = useAtlasStage(stageRef);
  const [hoverSector, setHoverSector] = useState<number | null>(null);
  // Which lines the selected page shows, on the map and in its card.
  const [lines, setLines] = useState({ wiki: true, similar: true });

  const ring = useMemo(() => layoutRing(sectors), [sectors]);
  const field = useMemo(() => layoutField(ring, degree, links), [ring, degree, links]);
  const titles = useMemo(() => ring.spikes.map((s) => info.get(s.id)?.title ?? s.id), [ring, info]);
  const insets = useMemo(() => insetsFor(size.wide, grouping), [size.wide, grouping]);
  const g = useMemo(() => ringGeometry(size.w, size.h, insets), [size, insets]);
  const labels = useMemo(() => layoutLabels(ring, g), [ring, g]);
  const matchedTotal = useMemo(() => {
    const on = lit ?? matches;
    return on ? ring.spikes.filter((s) => on.has(s.id)).length : null;
  }, [lit, matches, ring]);
  const spikeIndex = useMemo(() => new Map(ring.spikes.map((sp) => [sp.id, sp.index])), [ring]);
  /** A page's similar pages that are on the ring, best first, or none with the switch off. */
  const similarOf = useCallback(
    (id: string): SimilarPage[] =>
      lines.similar && similar ? similar(id).filter((p) => p.id !== id && spikeIndex.has(p.id)).slice(0, SIMILAR_CAP) : [],
    [lines.similar, similar, spikeIndex],
  );
  /** Per sector, how many of its pages no lesson links yet; null until the curriculum is in. */
  const gaps = useMemo(
    () => (taught ? new Map(ring.sectors.map((s) => [s.id, s.pageIds.filter((id) => !taught.has(id)).length])) : null),
    [ring, taught],
  );

  const { draw, baseRef, hotRef, paintBase, paintHot, resize } = useAtlasPaint(ring, g, size);
  const { worldRef, view, viewK, applyView, zoomView, resetView, toRing } = useAtlasView({
    draw,
    stageRef,
    size,
    paintBase,
    paintHot,
    resize,
  });
  const viewZoomed = viewK > 1;
  const { moving, zooming } = useAtlasAnimation({
    draw,
    hotRef,
    paintBase,
    paintHot,
    size,
    ring,
    g,
    degree,
    field,
    titles,
    grouping,
    matches,
    lit,
    taught,
    enterFrom,
  });
  const { cursor, setCursor, peek, setPeek, stepSpike, stepSector, onKeyDown } = useAtlasCursor(ring);
  const { onPointerMove, onPointerLeave, onPointerDown, onPointerUp, onClick } = useAtlasPointer({
    draw,
    stageRef,
    hotRef,
    tipRef,
    rect,
    view,
    applyView,
    toRing,
    paintHot,
    setCursor,
    setPeek,
    info,
    degree,
    taught,
    gaps,
  });

  const cursorSpike = cursor?.spike != null ? (ring.spikes[cursor.spike] ?? null) : null;

  // The selection and the hovered sector label into the hot layer.
  useLayoutEffect(() => {
    const d = draw.current;
    d.cursor = cursorSpike;
    d.cursorSector = cursor?.sector ?? null;
    d.hoverSector = hoverSector;
    d.wikiLines = lines.wiki;
    d.similar = cursorSpike ? similarOf(cursorSpike.id).map((p) => spikeIndex.get(p.id)!) : [];
    paintHot();
  }, [draw, cursorSpike, cursor, hoverSector, lines.wiki, similarOf, spikeIndex, paintHot]);

  // --- What's selected, in words --------------------------------------------------------
  const selSector = cursor ? ring.sectors[cursor.sector] : null;
  const selInfo = cursorSpike ? info.get(cursorSpike.id) : null;
  const announcement = !selSector
    ? ""
    : cursorSpike
      ? `${selInfo?.title ?? cursorSpike.id}, ${selSector.label}, ${degree.get(cursorSpike.id) ?? 0} links`
      : `${selSector.label}, ${selSector.pageIds.length} pages`;
  const pageTotal = ring.spikes.length;
  const titleOf = useCallback((id: string) => info.get(id)?.title ?? id, [info]);

  // With a Reading slot, the column shows the selection, or failing that the last thing pointed at.
  const readCursor = cursor ?? peek;
  const readSector = readCursor ? ring.sectors[readCursor.sector] : null;
  const readSpike = readCursor?.spike != null ? (ring.spikes[readCursor.spike] ?? null) : null;
  const readInfo = readSpike ? info.get(readSpike.id) : null;
  const spikeById = useMemo(() => new Map(ring.spikes.map((sp) => [sp.id, sp])), [ring]);
  const selectPage = useCallback(
    (id: string) => {
      const sp = spikeById.get(id);
      if (sp) setCursor({ sector: sp.sector, spike: sp.index });
    },
    [spikeById, setCursor],
  );
  const colorOf = useCallback(
    (id: string) => {
      const sp = spikeById.get(id);
      return sp ? ring.sectors[sp.sector].color : "var(--text-ghost)";
    },
    [spikeById, ring],
  );

  /** A page's links, grouped by kind when the caller knows the kinds, else one best-linked group. */
  const groupsOf = (spike: Spike): RelatedPages[] => {
    if (!lines.wiki) return [];
    if (related) {
      return related(spike.id)
        .filter((g) => CARD_GROUPS.includes(g.label))
        .map((g) => {
          const pages = g.pages.filter((p) => spikeById.has(p.id));
          return { ...g, pages: pages.slice(0, CARD_GROUP_CAP), more: g.more + Math.max(0, pages.length - CARD_GROUP_CAP) };
        })
        .filter((g) => g.pages.length > 0);
    }
    const near = [...(field.neighbours[spike.index] ?? [])].sort(
      (a, b) => (degree.get(ring.spikes[b].id) ?? 0) - (degree.get(ring.spikes[a].id) ?? 0),
    );
    if (!near.length) return [];
    return [
      {
        label: "Linked pages",
        pages: near.slice(0, NEIGHBOUR_LIST).map((j) => ({ id: ring.spikes[j].id, title: titleOf(ring.spikes[j].id) })),
        more: Math.max(0, near.length - NEIGHBOUR_LIST),
      },
    ];
  };

  const pageDetail = (spike: Spike) => (
    <AtlasPageDetail
      key={spike.id}
      pageId={spike.id}
      related={groupsOf(spike)}
      similar={similarOf(spike.id)}
      page={info.get(spike.id)}
      tags={info.get(spike.id)?.tags ?? []}
      activeTags={activeTags}
      onSelect={selectPage}
      onTagClick={onTagClick}
      colorOf={colorOf}
    />
  );

  /** A sector's best-linked pages, as buttons that select them. */
  const bestLinked = (sector: AtlasSector, n: number) => (
    <>
      <div className="panel-label reading-sub">Best linked</div>
      <ul className="reading-list">
        {sector.pageIds.slice(0, n).map((id) => (
          <li key={id}>
            <button type="button" className="reading-link" onClick={() => selectPage(id)}>
              {titleOf(id)}
            </button>
          </li>
        ))}
      </ul>
    </>
  );

  const actions = (sel: Cursor, spike: Spike | null) => (
    <div className="atlas-card-actions">
      <button type="button" className="pill-btn" aria-label="Previous" onClick={() => (spike ? stepSpike(-1) : stepSector(-1))}>
        ‹
      </button>
      <button type="button" className="pill-btn" aria-label="Next" onClick={() => (spike ? stepSpike(1) : stepSector(1))}>
        ›
      </button>
      {spike && (
        <button type="button" className="pill-btn" onClick={() => setCursor({ sector: sel.sector, spike: null })}>
          {ring.sectors[sel.sector]?.label ?? "Sector"}
        </button>
      )}
      {cursor && (
        <button type="button" className="pill-btn" onClick={() => setCursor(null)}>
          Clear
        </button>
      )}
    </div>
  );

  const legend = (
    <>
      <div className="atlas-card-legend">Dot size and spike length: links to and from a page</div>
      {taught && <div className="atlas-card-legend">Faint: no lesson links the page yet</div>}
    </>
  );

  const totals = (
    <>
      <div className="atlas-card-total">
        {matchedTotal != null ? `${matchedTotal} of ${pageTotal}` : pageTotal.toLocaleString("en-US")}
      </div>
      <div className="atlas-card-note">{matchedTotal != null ? "pages match" : "wiki pages"}</div>
      <div className="atlas-card-note">{totalLinks.toLocaleString("en-US")} links</div>
    </>
  );

  // The same selection in full, for the Reading slot.
  const readingBody = (
    <div className="reading-atlas">
      {readSector && readCursor ? (
        <>
          <div className="reading-kicker">
            <span className="cur-dot" style={{ background: readSector.color }} aria-hidden="true" />
            {readSector.label}
          </div>
          {readSpike ? (
            <>
              <h2 className="reading-title">{readInfo?.title ?? readSpike.id}</h2>
              {readInfo?.summary && <p className="reading-summary">{readInfo.summary}</p>}
              <div className="reading-meta">
                {degree.get(readSpike.id) ?? 0} links
                {taught && !taught.has(readSpike.id) && " · not yet in a lesson"}
              </div>
              {pageDetail(readSpike)}
            </>
          ) : (
            <>
              <h2 className="reading-title">{readSector.pageIds.length} pages</h2>
              {gaps?.get(readSector.id) ? <div className="reading-meta">{gapText(gaps.get(readSector.id)!)}</div> : null}
              {bestLinked(readSector, 8)}
            </>
          )}
          {actions(readCursor, readSpike)}
        </>
      ) : (
        <>
          <p className="reading-empty">
            Point at a page or a sector to read about it here. Click one to keep it here, then follow its links from page to page.
          </p>
          {legend}
        </>
      )}
    </div>
  );

  return (
    <div ref={stageRef} className={`atlas${moving || zooming ? " is-moving" : ""}${viewZoomed ? " is-zoomed" : ""}`}>
      <div ref={worldRef} className="atlas-world">
      <canvas ref={baseRef} className="atlas-canvas" aria-hidden="true" />
      <canvas
        ref={hotRef}
        className="atlas-canvas atlas-canvas--hot"
        tabIndex={0}
        // A canvas has no native semantics; "application" hands arrow keys to the page (labelled below).
        // eslint-disable-next-line jsx-a11y/no-interactive-element-to-noninteractive-role
        role="application"
        aria-label={`Atlas of ${pageTotal} wiki pages in ${ring.sectors.length} sectors, one dot and one spike per page; a bigger dot or longer spike means more links. Left and right arrows step through pages, up and down through sectors, Escape clears. Everything here is also under "Browse as a list".`}
        onPointerMove={onPointerMove}
        onPointerLeave={onPointerLeave}
        onPointerDown={onPointerDown}
        onPointerUp={onPointerUp}
        onClick={onClick}
        onKeyDown={onKeyDown}
      />

      <AtlasLabels
        width={size.w}
        height={size.h}
        g={g}
        ring={ring}
        labels={labels}
        gaps={gaps}
        onSelect={(sector) => setCursor({ sector, spike: null })}
        onHover={setHoverSector}
      />

      </div>
      {reading && createPortal(readingBody, reading)}

      {/* The corner beside the ring: the totals, and without a Reading slot the selection's card. */}
      <div className="atlas-corner">
      {!reading && selSector && cursor && (
        <div className="atlas-card atlas-card--dock">
          <div className="atlas-card-sector">
            <span className="cur-dot" style={{ background: selSector.color }} aria-hidden="true" />
            {selSector.label}
          </div>
          {cursorSpike ? (
            <>
              <div className="atlas-card-title">{selInfo?.title ?? cursorSpike.id}</div>
              {selInfo?.summary && <div className="atlas-card-summary">{selInfo.summary}</div>}
              <div className="atlas-card-note">
                {degree.get(cursorSpike.id) ?? 0} links
                {taught && !taught.has(cursorSpike.id) && " · not yet in a lesson"}
              </div>
              <div className="atlas-card-links">{pageDetail(cursorSpike)}</div>
            </>
          ) : (
            <>
              <div className="atlas-card-title">{selSector.pageIds.length} pages</div>
              {gaps?.get(selSector.id) ? <div className="atlas-card-note">{gapText(gaps.get(selSector.id)!)}</div> : null}
              <div className="atlas-card-links">{bestLinked(selSector, 6)}</div>
            </>
          )}
          {actions(cursor, cursorSpike)}
        </div>
      )}
      <div className="atlas-totals">
        {totals}
        {!reading && !cursor && legend}
      </div>
      </div>

      <div className="atlas-lines" role="group" aria-label="Lines to show from the selected page">
        <button
          type="button"
          className="pill-btn"
          aria-pressed={lines.wiki}
          title="Wikilinks: pages this one links or is linked from"
          onClick={() => setLines((l) => ({ ...l, wiki: !l.wiki }))}
        >
          — wiki links
        </button>
        {similar && (
          <button
            type="button"
            className="pill-btn"
            aria-pressed={lines.similar}
            title="Pages whose text is closest to this one's, linked or not"
            onClick={() => setLines((l) => ({ ...l, similar: !l.similar }))}
          >
            ┄ similar
          </button>
        )}
      </div>

      <div className="atlas-zoom" role="group" aria-label="Zoom the atlas">
        <button type="button" className="pill-btn" aria-label="Zoom in" onClick={() => zoomView(1.5)}>
          +
        </button>
        <button type="button" className="pill-btn" aria-label="Zoom out" disabled={!viewZoomed} onClick={() => zoomView(1 / 1.5)}>
          −
        </button>
        <button type="button" className="pill-btn" disabled={!viewZoomed} onClick={resetView}>
          Reset
        </button>
      </div>

      {/* The keyboard and screen-reader alternative the canvas label points at. */}
      <details className="atlas-browse">
        <summary className="pill-btn">Browse as a list</summary>
        <div className="atlas-browse-body">
          <AtlasList sectors={ring.sectors} grouping={grouping} titleOf={titleOf} matches={lit ?? matches} taught={taught} />
        </div>
      </details>

      <div ref={tipRef} className="atlas-tip" style={{ width: TOOLTIP_W }} hidden aria-hidden="true" />
      <div className="sr-only" aria-live="polite">
        {announcement}
      </div>
    </div>
  );
}
