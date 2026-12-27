import { readdirSync, readFileSync, statSync } from "node:fs";

/** Every stylesheet under a directory, read from disk (Vitest empties CSS imports under `css: false`).
 *  `dir` is an absolute path; the caller derives it from its own `import.meta.url`. */
export function stylesheets(dir: string): { file: string; css: string }[] {
  return readdirSync(dir).flatMap((name) => {
    const path = `${dir.replace(/\/$/, "")}/${name}`;
    if (statSync(path).isDirectory()) return stylesheets(path);
    return name.endsWith(".css") ? [{ file: name, css: readFileSync(path, "utf8") }] : [];
  });
}

export const withoutComments = (css: string) => css.replace(/\/\*[\s\S]*?\*\//g, "");

/** Hex colours (#rgb to #rrggbbaa) in the rules, ignoring comments. */
export const hexColours = (css: string) => withoutComments(css).match(/#[0-9a-fA-F]{3,8}\b/g) ?? [];

/** Default AI-generated CSS: gradients, backdrop blur, gradient-clipped text, shadow blurs of 60px or more,
 *  and `transition: all`. Returns the offending declarations, ignoring comments. Plain CSS on tokens needs none. */
export const aiCssTells = (css: string): string[] => {
  const rules = withoutComments(css);
  const tells = [
    ...(rules.match(/[\w-]*gradient\(/g) ?? []),
    ...(rules.match(/(?:-webkit-)?backdrop-filter\s*:[^;}]*/g) ?? []),
    ...(rules.match(/(?:-webkit-)?background-clip\s*:\s*text/g) ?? []),
    ...(rules.match(/transition\s*:\s*all\b[^;}]*/g) ?? []),
  ];
  for (const m of rules.matchAll(/box-shadow\s*:([^;}]*)/g)) {
    // A shadow is `x y blur [spread] colour`; the blur is the third length. Split layers on top-level commas.
    for (const layer of m[1].split(/,(?![^(]*\))/)) {
      const lengths = layer.replace(/\([^)]*\)/g, "").match(/-?\d*\.?\d+(?:px)?(?=\s|$)/g) ?? [];
      if (lengths.length >= 3 && parseFloat(lengths[2]) >= 60) tells.push(`box-shadow:${layer.trim()}`);
    }
  }
  return tells;
};

/** Section headers: `/* ---- Title ---- *\/` comments. */
export const sectionHeaders = (css: string) =>
  [...css.matchAll(/\/\*\s*-{3,}\s*(.+?)\s*-{3,}\s*\*\//g)].map((m) => m[1]);

export const duplicates = (items: string[]) => items.filter((x, i) => items.indexOf(x) !== i);
