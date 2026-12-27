/** Wire shapes of the intake, placement and syllabus routes (`librarian.api.routers.intake`). */
import { z } from "zod";

export const tierSchema = z.enum(["foundations", "practitioner", "specialist"]);
export type Tier = z.infer<typeof tierSchema>;

const blockSchema = z.object({
  subject: z.string(),
  block: z.number(),
  questions: z.array(z.object({ key: z.string(), prompt: z.string(), options: z.array(z.string()) })),
});
export type IntakeBlock = z.infer<typeof blockSchema>;

/** GET /api/intake, and the reply of both intake POSTs. */
export const intakeStateSchema = z.object({
  state: z.enum(["none", "in_progress", "done"]),
  offered: z.array(z.object({ subject: z.string(), title: z.string(), testable: z.boolean() })),
  choices: z.object({ roles: z.array(z.string()), goals: z.array(z.string()), experience: z.array(z.string()) }),
  interests: z
    .object({ modules: z.array(z.string()), restatement: z.string(), interpreted: z.boolean() })
    .nullable(),
  block: blockSchema.nullable(),
  retakeAt: z.string().nullable(),
});
export type IntakeState = z.infer<typeof intakeStateSchema>;

const placementSchema = z.object({
  subject: z.string(),
  suggested: tierSchema,
  chosen: tierSchema,
  source: z.enum(["test", "goal", "override"]),
  borderlineWith: tierSchema.nullable(),
  selfRating: z.string().nullish(),
});
export type Placement = z.infer<typeof placementSchema>;

const reviewSchema = z.object({
  subject: z.string(),
  result: z.string().nullable(),
  prompt: z.string(),
  options: z.array(z.string()),
  answer: z.string(),
  explanation: z.string(),
});

/** GET /api/placement. `review` is empty until a sitting is complete. */
export const placementsSchema = z.object({ placements: z.array(placementSchema), review: z.array(reviewSchema) });
export type Placements = z.infer<typeof placementsSchema>;

/** PUT /api/placement/{subject}. */
export const placementListSchema = z.object({ placements: z.array(placementSchema) });

const unitSchema = z.object({
  id: z.string(),
  title: z.string(),
  summary: z.string(),
  tier: z.string(),
  depths: z.array(z.string()),
  status: z.enum(["assigned", "offered", "nearest", "untiered", "background"]),
  /** For a background unit: the ids of the notes on the path that require it. */
  neededBy: z.array(z.string()).optional(),
  done: z.boolean(),
});
export type SyllabusUnit = z.infer<typeof unitSchema>;

const moduleSchema = z.object({
  id: z.string(),
  ref: z.string(),
  title: z.string(),
  focus: z.boolean(),
  units: z.array(unitSchema),
  assigned: z.number(),
  done: z.number(),
  gap: z.string(),
  practice: z.object({ flashcards: z.number(), questions: z.number(), problems: z.number() }),
});
export type SyllabusModule = z.infer<typeof moduleSchema>;

const subjectSchema = z.object({
  subject: z.string(),
  title: z.string(),
  tier: tierSchema,
  source: z.string(),
  open: z.array(z.string()),
  practice: z.object({
    flashcards: z.array(z.string()),
    quizzes: z.array(z.string()),
    labs: z.array(z.string()),
    drills: z.array(z.string()),
    reading: z.string(),
  }),
  modules: z.array(moduleSchema),
  assigned: z.number(),
  done: z.number(),
  offered: z.number(),
  untiered: z.number(),
});
export type SyllabusSubject = z.infer<typeof subjectSchema>;

/** GET /api/syllabus: built from the caller's tiers on every read. */
export const syllabusSchema = z.object({
  intake: z.enum(["none", "in_progress", "done"]),
  subjects: z.array(subjectSchema),
  gaps: z.array(z.object({ subject: z.string(), module: z.string(), title: z.string(), reason: z.string() })),
});
export type Syllabus = z.infer<typeof syllabusSchema>;
