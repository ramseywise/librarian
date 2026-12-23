import { describe, expect, it } from "vitest";
import type { Edge, Node } from "@xyflow/react";

import { basePositionsOf, laidOutNodes, placedPositionsOf, subgraphPositionsOf, type Clusters } from "../layoutSteps";
import type { WikiEdgeData, WikiNodeData } from "../../../types";

const node = (id: string): Node<WikiNodeData> => ({
  id,
  position: { x: -1, y: -1 },
  data: { title: id, tags: ["rag", "concept"], domain: ["rag"], typeTag: "concept", summary: "", updated: "", path: "", dimmed: false, highlighted: false },
});
const edge = (source: string, target: string): Edge<WikiEdgeData> => ({
  id: `${source}->${target}`,
  source,
  target,
  data: { edgeType: "wikilink" },
});

const nodes = [node("a"), node("b"), node("c")];
const links = [edge("a", "b"), edge("b", "c")];
const base = { hasNodes: true, onAtlas: false, umapPositions: null, umapFailed: false, baseNodes: nodes, wikilinkEdges: links };

describe("basePositionsOf", () => {
  it("is null on the atlas and with no pages", () => {
    expect(basePositionsOf({ ...base, onAtlas: true, layout: "dagre" })).toBeNull();
    expect(basePositionsOf({ ...base, hasNodes: false, layout: "dagre" })).toBeNull();
  });

  it("waits for UMAP rather than piling cards at the origin", () => {
    expect(basePositionsOf({ ...base, layout: "umap-semantic" })).toBeNull();
  });

  it("places pages UMAP left out, and falls back to dagre when UMAP failed", () => {
    const umap = basePositionsOf({ ...base, layout: "umap-semantic", umapPositions: { a: { x: 10, y: 20 } } });
    expect(umap?.a).toEqual({ x: 10, y: 20 });
    expect(Object.keys(umap ?? {}).sort()).toEqual(["a", "b", "c"]);

    const fallback = basePositionsOf({ ...base, layout: "umap-semantic", umapFailed: true });
    expect(fallback).toEqual(basePositionsOf({ ...base, layout: "dagre" }));
    expect(Object.keys(fallback ?? {}).sort()).toEqual(["a", "b", "c"]);
  });
});

describe("subgraphPositionsOf", () => {
  const positions = { a: { x: 0, y: 0 }, b: { x: 1, y: 1 }, c: { x: 2, y: 2 } };

  it("keeps the base positions under UMAP or with nothing to narrow to", () => {
    expect(subgraphPositionsOf(positions, new Set(["a"]), "umap-semantic", nodes, links)).toBe(positions);
    expect(subgraphPositionsOf(positions, null, "dagre", nodes, links)).toBe(positions);
    expect(subgraphPositionsOf(null, new Set(["a"]), "dagre", nodes, links)).toBeNull();
  });

  it("re-runs dagre on the subgraph only", () => {
    const out = subgraphPositionsOf(positions, new Set(["a", "b"]), "dagre", nodes, links);
    expect(out?.c).toEqual(positions.c);
    expect(out?.a).not.toEqual(positions.a);
  });
});

describe("placedPositionsOf", () => {
  const positions = { a: { x: 0, y: 0 }, b: { x: 0, y: 0 } };
  const args = { positions, rendered: null, baseNodes: nodes.slice(0, 2), scopeIds: null, clusters: null };

  it("leaves dagre output alone", () => {
    expect(placedPositionsOf({ ...args, layout: "dagre" })).toBe(positions);
  });

  it("takes the cluster positions over UMAP ones", () => {
    const clusters: Clusters = { positions: { a: { x: 5, y: 5 } }, skeleton: new Set(), depth: new Map() };
    expect(placedPositionsOf({ ...args, layout: "umap-semantic", clusters })).toEqual({ a: { x: 5, y: 5 }, b: { x: 0, y: 0 } });
  });

  it("spreads overlapping UMAP cards", () => {
    const out = placedPositionsOf({ ...args, layout: "umap-semantic" });
    expect(out?.a).not.toEqual(out?.b);
  });
});

describe("laidOutNodes", () => {
  it("keeps the rendered pages at their placed positions, with a depth when clustered", () => {
    const out = laidOutNodes({ a: { x: 3, y: 4 } }, nodes, new Set(["a", "b"]), new Map([["a", 0]]));
    expect(out.map((n) => n.id)).toEqual(["a", "b"]);
    expect(out[0].position).toEqual({ x: 3, y: 4 });
    expect(out[1].position).toEqual({ x: -1, y: -1 });
    expect(out[0].data.depth).toBe(0);
    expect(laidOutNodes({}, nodes, null, undefined)[0].data).toBe(nodes[0].data);
  });
});
