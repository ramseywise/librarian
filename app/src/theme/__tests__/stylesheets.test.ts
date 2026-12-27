import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { aiCssTells, duplicates, hexColours, sectionHeaders, stylesheets } from "./stylesheets";

// A variable, not an inline `import.meta.url`: Vite rewrites `new URL("x", import.meta.url)` to an asset URL.
const here = import.meta.url;
const srcDir = decodeURIComponent(new URL("../../", here).pathname);
const source = (rel: string) => readFileSync(decodeURIComponent(new URL(rel, here).pathname), "utf8");
const sheets = stylesheets(srcDir);

describe("stylesheets", () => {
  it("finds the sheets, so the checks below are not vacuous", () => {
    const files = sheets.map((s) => s.file);
    for (const f of ["tokens.css", "ui.css", "graph.css", "filter.css", "card.css", "chat.css", "courses.css"]) {
      expect(files, f).toContain(f);
    }
    expect(files).not.toContain("components.css");
    expect(files).not.toContain("light.css");
  });

  it("writes no hex colour outside tokens.css", () => {
    const found = sheets.filter((s) => s.file !== "tokens.css").map((s) => [s.file, hexColours(s.css)] as const);
    expect(found.filter(([, hexes]) => hexes.length > 0)).toEqual([]);
  });

  it("writes no gradient, backdrop blur, gradient text, 60px+ shadow blur or transition: all", () => {
    const found = sheets.map((s) => [s.file, aiCssTells(s.css)] as const);
    expect(found.filter(([, tells]) => tells.length > 0)).toEqual([]);
  });

  it("repeats no section header within one stylesheet", () => {
    const repeated = sheets.map((s) => [s.file, duplicates(sectionHeaders(s.css))] as const);
    expect(repeated.filter(([, d]) => d.length > 0)).toEqual([]);
  });

  it("imports tokens.css then ui.css in main.tsx only", () => {
    const main = source("../../main.tsx");
    expect(main.indexOf("theme/tokens.css")).toBeGreaterThan(-1);
    expect(main.indexOf("theme/ui.css")).toBeGreaterThan(main.indexOf("theme/tokens.css"));
    expect(main.indexOf("./App")).toBeGreaterThan(main.indexOf("theme/ui.css"));
    expect(source("../../App.tsx")).not.toMatch(/^import\s+"[^"]*theme\/(tokens|ui)\.css"/m);
  });
});

describe("the checks have teeth", () => {
  it("sees a hex colour, but not one in a comment", () => {
    expect(hexColours(".a { color: #fff; background: #0b0b0b80; }")).toEqual(["#fff", "#0b0b0b80"]);
    expect(hexColours("/* #fff */ .a { color: var(--x); }")).toEqual([]);
  });

  it("sees each default AI-CSS tell, but not a comment or a small shadow", () => {
    expect(aiCssTells(".a { background: linear-gradient(red, blue); }")).toHaveLength(1);
    expect(aiCssTells(".a { background: radial-gradient(circle, red, blue); }")).toHaveLength(1);
    expect(aiCssTells(".a { backdrop-filter: blur(8px); }")).toHaveLength(1);
    expect(aiCssTells(".a { background-clip: text; }")).toHaveLength(1);
    expect(aiCssTells(".a { transition: all var(--dur-fast); }")).toHaveLength(1);
    expect(aiCssTells(".a { box-shadow: 0 10px 80px rgba(0,0,0,.4); }")).toHaveLength(1);
    expect(aiCssTells(".a { box-shadow: 0 1px 2px #000, 0 20px 60px 0 var(--x); }")).toHaveLength(1);
    expect(aiCssTells(".a { box-shadow: 0 4px 12px var(--x); transition: border-color var(--dur-fast); }")).toEqual([]);
    expect(aiCssTells("/* linear-gradient(a) transition: all */ .a { color: var(--x); }")).toEqual([]);
  });

  it("sees a repeated section header", () => {
    const css = "/* ---- Chat ---- */\n.a{}\n/* ---- Graph ---- */\n.b{}\n/* ---- Chat ---- */\n.c{}";
    expect(sectionHeaders(css)).toEqual(["Chat", "Graph", "Chat"]);
    expect(duplicates(sectionHeaders(css))).toEqual(["Chat"]);
  });
});
