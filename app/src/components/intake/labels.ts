import type { Tier } from "../../schemas/intake";

/** The words a learner reads for the stored values. Wording describes the path, never the person. */
export const TIERS: Tier[] = ["foundations", "practitioner", "specialist"];

export const TIER_LABEL: Record<Tier, string> = {
  foundations: "Foundations",
  practitioner: "Practitioner",
  specialist: "Specialist",
};

export const TIER_PATH: Record<Tier, string> = {
  foundations: "The main ideas across every module, with the working detail folded away until you want it.",
  practitioner: "A short lead-in, then everything you need to do the work; the research depth is folded away.",
  specialist: "The research and senior-level depth in full, with the working material kept as review.",
};

export const ROLE_LABEL: Record<string, string> = {
  product: "Product or management",
  analyst: "Analyst",
  engineer: "Software or data engineer",
  "ml-engineer": "ML or AI engineer",
  researcher: "Researcher",
  other: "Something else",
};

export const GOAL_LABEL: Record<string, string> = {
  "main-ideas": "Understand the main ideas",
  "do-the-work": "Be able to do the work",
  "go-deep": "Go deep: research and senior-level depth",
};

export const EXPERIENCE_LABEL: Record<string, string> = {
  never: "Never used it",
  "read-about": "Read about it",
  "use-at-work": "Use it at work",
  "could-teach": "Could teach it",
};

export const DEPTH_LABEL: Record<string, string> = { intro: "Main ideas", core: "Working detail", deep: "In depth" };

export const label = (map: Record<string, string>, key: string) => map[key] ?? key;
