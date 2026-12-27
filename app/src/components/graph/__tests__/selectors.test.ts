import { describe, expect, it } from "vitest";
import type { Edge, Node } from "@xyflow/react";

import {
  ALL_NODES_LIMIT,
  briefScopeOf,
  chatHighlightOf,
  filterIdsOf,
  isStaleRoute,
  nextCapOf,
  pageLevelPath,
  rankWeightsOf,
  revealedBy,
  scopeOf,
  similarIndex,
  statusTextOf,
  type RevealSources,
} from "../selectors";
import { degreeOf } from "../../../utils/graphView";
import { rankGraph } from "../../../utils/neighbourRank";
import type { AtlasSector } from "../../../utils/atlas";
import type { MapView } from "../../../utils/mapRoute";
import type { EdgeVisibility, WikiEdgeData, WikiNodeData } from "../../../types";

const node = (id: string, domain: string, tags: string[] = [domain, "concept"]): Node<WikiNodeData> => ({
  id,
  position: { x: 0, y: 0 },
  data: { title: id.toUpperCase(), tags, domain: [domain], typeTag: "concept", summary: "", updated: "", path: "", dimmed: false, highlighted: false },
});
const edge = (source: string, target: string, edgeType: WikiEdgeData["edgeType"] = "wikilink", score?: number): Edge<WikiEdgeData> => ({
  id: `${edgeType}:${source}->${target}`,
  source,
  target,
  data: { edgeType, ...(score == null ? {} : { score }) },
});

const OFF: EdgeVisibility = { wikilink: false, semantic: false, module: false, term: false, "course-order": false, "tag-shared": false };
const sector = (id: string, pageIds: string[]): AtlasSector => ({ id, label: id, color: "#000", pageIds });

describe("rankWeightsOf", () => {
  it("keeps only the kinds whose connection is on", () => {
    expect(rankWeightsOf(OFF)).toEqual({});
    expect(Object.keys(rankWeightsOf({ ...OFF, wikilink: true })).sort()).toEqual(["link", "typed"]);
    expect(Object.keys(rankWeightsOf({ ...OFF, semantic: true }))).toEqual(["similar"]);
  });

  it("counts notes while either same module or course order is on", () => {
    expect(Object.keys(rankWeightsOf({ ...OFF, module: true })).sort()).toEqual(["module", "note"]);
    expect(Object.keys(rankWeightsOf({ ...OFF, "course-order": true })).sort()).toEqual(["course", "note"]);
  });
});

describe("revealedBy", () => {
  const nodes = [node("a", "rag"), node("b", "rag"), node("c", "eval", ["eval", "rag", "concept"]), node("d", "rag")];
  const links = [edge("a", "b")];
  const base = (edgeVis: EdgeVisibility): RevealSources => ({
    nodeById: new Map(nodes.map((n) => [n.id, n])),
    edgeVis,
    wikilinkEdges: links,
    semanticEdges: [edge("a", "d", "semantic", 0.9)],
    pageModules: new Map(),
    facets: new Map([["tag:rag", new Set(["a", "b", "c", "d"])]]),
    domains: ["rag", "eval"],
    degree: degreeOf(links),
  });

  it("falls back to wikilink neighbours when every connection is off", () => {
    expect(revealedBy("a", base(OFF))).toEqual(["b"]);
  });

  it("takes semantic neighbours while they are shown", () => {
    expect(revealedBy("a", base({ ...OFF, semantic: true }))).toEqual(["d"]);
  });

  it("reveals shared-tag pages across directories only", () => {
    expect(revealedBy("a", base({ ...OFF, "tag-shared": true }))).toEqual(["c"]);
  });
});

describe("scopeOf", () => {
  const links = [edge("p", "q"), edge("q", "r")];
  const common = {
    knownPage: (id: string) => ["p", "q", "r"].includes(id),
    wikilinkEdges: links,
    degree: degreeOf(links),
  };

  it("is null on the atlas and on All", () => {
    const ranking = rankGraph({ links, groups: [], readingOrder: [], weights: {} });
    for (const mapView of [{ level: "atlas", grouping: "domain" }, { level: "all", tags: [] }] as MapView[]) {
      expect(scopeOf({ ...common, mapView, sector: null, primaryIds: null, cap: 10, ranking })).toBeNull();
    }
  });

  it("narrows a sector by the filter, then caps it, and counts what the filter kept", () => {
    const ranking = rankGraph({ links, groups: [], readingOrder: [], weights: {} });
    const mapView: MapView = { level: "sector", grouping: "wiki", sector: "s", cap: 1 };
    const s = sector("s", ["p", "q", "r"]);
    expect(scopeOf({ ...common, mapView, sector: s, primaryIds: new Set(["q", "r"]), cap: 1, ranking })).toEqual({
      ids: new Set(["q"]),
      total: 2,
    });
  });

  it("is null for a page it does not know", () => {
    const ranking = rankGraph({ links, groups: [], readingOrder: [], weights: {} });
    const mapView: MapView = { level: "page", grouping: "wiki", sector: "s", page: "zz", cap: 5 };
    expect(scopeOf({ ...common, mapView, sector: sector("s", []), primaryIds: null, cap: 5, ranking })).toBeNull();
  });

  it("walks links by distance when no ranked kind reaches the page, and ranks otherwise", () => {
    const mapView: MapView = { level: "page", grouping: "wiki", sector: "s", page: "p", cap: 5 };
    const unranked = rankGraph({ links, groups: [], readingOrder: [], weights: {} });
    const byDistance = scopeOf({ ...common, mapView, sector: sector("s", []), primaryIds: null, cap: 5, ranking: unranked });
    expect(byDistance?.ids).toEqual(new Set(["p", "q", "r"]));
    expect(byDistance).not.toHaveProperty("scores");

    const ranked = rankGraph({ links, groups: [], readingOrder: [], weights: rankWeightsOf({ ...OFF, wikilink: true }) });
    const byRank = scopeOf({ ...common, mapView, sector: sector("s", []), primaryIds: null, cap: 5, ranking: ranked });
    expect(byRank).toHaveProperty("scores");
    expect(byRank?.ids.has("p")).toBe(true);
  });
});

describe("filterIdsOf", () => {
  const links = [edge("x", "a"), edge("x", "b"), edge("y", "a")];
  const primary = new Set(["a", "b"]);

  it("is null off All or with no filter", () => {
    expect(filterIdsOf(false, primary, new Set(["rag"]), links)).toBeNull();
    expect(filterIdsOf(true, null, new Set(), links)).toBeNull();
  });

  it("adds bridges for a directory filter but not for a module", () => {
    expect(filterIdsOf(true, primary, new Set(["rag"]), links)).toEqual(new Set(["a", "b", "x"]));
    expect(filterIdsOf(true, primary, new Set(["module:c/m"]), links)).toBe(primary);
  });
});

describe("isStaleRoute", () => {
  const ok = { knownPage: (id: string) => id === "p", facetsPending: false, restoringTags: false, pagesInFilter: 10 };
  const s = sector("s", ["p"]);

  it("flags a retired sector or an unknown page", () => {
    expect(isStaleRoute({ ...ok, mapView: { level: "sector", grouping: "wiki", sector: "gone", cap: 15 }, sector: null })).toBe(true);
    expect(isStaleRoute({ ...ok, mapView: { level: "page", grouping: "wiki", sector: "s", page: "zz", cap: 25 }, sector: s })).toBe(true);
    expect(isStaleRoute({ ...ok, mapView: { level: "page", grouping: "wiki", sector: "s", page: "p", cap: 25 }, sector: s })).toBe(false);
  });

  it("flags All only once the filter is settled and still too large", () => {
    const all: MapView = { level: "all", tags: ["rag"] };
    const big = { ...ok, mapView: all, sector: null, pagesInFilter: ALL_NODES_LIMIT };
    expect(isStaleRoute(big)).toBe(true);
    expect(isStaleRoute({ ...big, facetsPending: true })).toBe(false);
    expect(isStaleRoute({ ...big, restoringTags: true })).toBe(false);
    expect(isStaleRoute({ ...big, pagesInFilter: ALL_NODES_LIMIT - 1 })).toBe(false);
  });

  it("never flags the atlas", () => {
    expect(isStaleRoute({ ...ok, mapView: { level: "atlas", grouping: "domain" }, sector: null })).toBe(false);
  });
});

describe("pageLevelPath", () => {
  it("routes to the page in the sector its grouping puts it in", () => {
    expect(pageLevelPath({ id: "rrf", domain: "rag" }, "wiki", [])).toBe("/map/wiki/rag/rrf");
  });
});

describe("chatHighlightOf", () => {
  it("drops a lone citation of the level's own page", () => {
    expect(chatHighlightOf(new Set(["p"]), "p")).toBeUndefined();
  });

  it("keeps it otherwise", () => {
    const two = new Set(["p", "q"]);
    expect(chatHighlightOf(two, "p")).toBe(two);
    const other = new Set(["q"]);
    expect(chatHighlightOf(other, "p")).toBe(other);
    expect(chatHighlightOf(other, null)).toBe(other);
    expect(chatHighlightOf(undefined, "p")).toBeUndefined();
  });
});

describe("similarIndex", () => {
  it("lists both ends of each scored edge, best first, and skips unscored ones", () => {
    const similar = similarIndex(
      [edge("a", "b", "semantic", 0.5), edge("c", "a", "semantic", 0.9), edge("a", "d", "semantic")],
      (id) => id.toUpperCase(),
    );
    expect(similar("a")).toEqual([
      { id: "c", title: "C", score: 0.9 },
      { id: "b", title: "B", score: 0.5 },
    ]);
    expect(similar("b")).toEqual([{ id: "a", title: "A", score: 0.5 }]);
    expect(similar("d")).toEqual([]);
  });
});

describe("statusTextOf", () => {
  it("names each connection state", () => {
    const s = (connected: boolean, hasNodes: boolean, full: boolean, loadingUmap = false) =>
      statusTextOf({ connected, hasNodes, full, loadingUmap });
    expect(s(false, false, false)).toBe("○ starting server…");
    expect(s(false, true, false)).toBe("● ready");
    expect(s(false, true, true)).toBe("○ reconnecting…");
    expect(s(true, true, true, true)).toBe("● computing layout…");
    expect(s(true, true, true)).toBe("● live");
  });
});

describe("nextCapOf", () => {
  it("doubles toward the total and stops when everything is shown", () => {
    expect(nextCapOf(null, 15)).toBeNull();
    expect(nextCapOf({ ids: new Set(), total: 15 }, 15)).toBeNull();
    expect(nextCapOf({ ids: new Set(), total: 100 }, 15)).toBe(30);
    expect(nextCapOf({ ids: new Set(), total: 20 }, 15)).toBe(20);
    expect(nextCapOf({ ids: new Set(), total: 10_000 }, 2000)).toBe(2400);
  });
});

describe("briefScopeOf", () => {
  const areas = [{ id: "retrieval", label: "Retrieval", domains: ["rag", "search"] }] as never;

  it("briefs an area on its first directory and a directory on itself", () => {
    expect(briefScopeOf(null, "domain", areas)).toBeUndefined();
    expect(briefScopeOf(sector("retrieval", []), "domain", areas)).toBe("rag");
    expect(briefScopeOf(sector("llm", []), "domain", areas)).toBe("llm");
    expect(briefScopeOf(sector("retrieval", []), "wiki", areas)).toBe("retrieval");
  });
});
