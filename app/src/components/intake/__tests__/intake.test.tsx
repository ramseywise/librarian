import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { IntakeView } from "../IntakeView";
import { SyllabusView } from "../SyllabusView";

const base = {
  state: "none",
  offered: [
    { subject: "data-science", title: "Data Science", testable: true },
    { subject: "generative-ai", title: "Generative AI", testable: false },
  ],
  choices: { roles: ["analyst", "engineer"], goals: ["main-ideas", "do-the-work"], experience: ["never", "use-at-work"] },
  profile: null,
  interests: null,
  block: null,
  retakeAt: null,
};
const block = {
  subject: "data-science",
  block: 1,
  questions: [
    { key: "q1", prompt: "What does a decision tree split on?", options: ["A feature threshold", "A learning rate"] },
    { key: "q2", prompt: "What is overfitting?", options: ["Memorising noise", "A small model"] },
  ],
};
const placement = {
  subject: "data-science", suggested: "practitioner", chosen: "practitioner", source: "test",
  borderlineWith: "specialist", selfRating: "use-at-work",
};

type Call = { url: string; method: string; body: unknown };

/** Stub fetch from a table of `METHOD url` → reply, recording every call. */
function serve(routes: Record<string, unknown>) {
  const calls: Call[] = [];
  vi.stubGlobal("fetch", vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const url = String(input);
    const method = init?.method ?? "GET";
    calls.push({ url, method, body: init?.body ? JSON.parse(String(init.body)) : undefined });
    const reply = routes[`${method} ${url}`];
    return new Response(JSON.stringify(reply ?? {}), { status: reply === undefined ? 404 : 200 });
  }));
  return calls;
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("IntakeView", () => {
  it("sends the profile once a role, a goal and a subject are chosen", async () => {
    const calls = serve({ "GET /api/intake": base, "POST /api/intake/profile": { ...base, state: "in_progress", block } });
    render(<IntakeView navigate={vi.fn()} />);
    const start = await screen.findByRole("button", { name: "Start" });
    expect(start).toBeDisabled();
    fireEvent.click(screen.getByLabelText("Analyst"));
    fireEvent.click(screen.getByLabelText("Be able to do the work"));
    fireEvent.click(screen.getByLabelText("Data Science"));
    fireEvent.change(screen.getByLabelText("Experience with Data Science"), { target: { value: "use-at-work" } });
    fireEvent.click(screen.getByLabelText("Generative AI"));
    expect(screen.getByText("No questions yet: placed from your goal.")).toBeInTheDocument();
    fireEvent.click(start);

    expect(await screen.findByRole("heading", { name: "Data Science: part 1 of 2" })).toBeInTheDocument();
    expect(calls.find((c) => c.method === "POST")?.body).toEqual({
      role: "analyst", goal: "do-the-work", subjects: ["data-science", "generative-ai"],
      experience: { "data-science": "use-at-work", "generative-ai": "never" },
      untested: [], hoursPerWeek: null, experienceText: "", interestsText: "",
    });
  });

  it("sends a block only when every question is answered, with \"I don't know\" as null", async () => {
    const calls = serve({
      "GET /api/intake": { ...base, state: "in_progress", block },
      "POST /api/intake/answers": { ...base, state: "done" },
      "GET /api/placement": { placements: [placement], review: [] },
    });
    render(<IntakeView navigate={vi.fn()} />);
    const go = await screen.findByRole("button", { name: "Continue" });
    fireEvent.click(screen.getByLabelText("A feature threshold"));
    expect(go).toBeDisabled();
    const second = screen.getByRole("group", { name: "2. What is overfitting?" });
    fireEvent.click(within(second).getByLabelText("I don't know"));
    fireEvent.click(go);

    expect(await screen.findByRole("heading", { name: "Data Science: Practitioner" })).toBeInTheDocument();
    const sent = calls.find((c) => c.method === "POST")?.body as { answers: { key: string; choice: string | null }[] };
    expect(sent.answers.map((a) => [a.key, a.choice])).toEqual([["q1", "A feature threshold"], ["q2", null]]);
  });

  it("shows the suggestion with what it rests on, and saves a different tier", async () => {
    const review = [{
      subject: "data-science", result: "wrong", prompt: "What is overfitting?",
      options: ["Memorising noise", "A small model"], answer: "Memorising noise", explanation: "It fits the sample, not the pattern.",
    }];
    const navigate = vi.fn();
    const calls = serve({
      "GET /api/intake": { ...base, state: "done", retakeAt: "2999-01-01T00:00:00Z" },
      "GET /api/placement": { placements: [placement], review },
      "PUT /api/placement/data-science": { placements: [{ ...placement, chosen: "specialist", source: "override" }] },
    });
    render(<IntakeView navigate={navigate} />);
    const card = within(await screen.findByRole("region", { name: "Data Science" }));
    expect(card.getByText(/between Practitioner and Specialist/)).toBeInTheDocument();
    expect(card.getByText(/You rated yourself: use it at work/)).toBeInTheDocument();
    expect(screen.getByText("Answer: Memorising noise", { exact: false })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Take it again" })).toBeNull();

    fireEvent.click(card.getByRole("button", { name: "Specialist" }));
    expect(await card.findByRole("heading", { name: "Data Science: Specialist" })).toBeInTheDocument();
    expect(card.getByText(/Your choice; the suggestion was Practitioner/)).toBeInTheDocument();
    expect(calls.find((c) => c.method === "PUT")?.body).toEqual({ tier: "specialist" });

    fireEvent.click(screen.getByRole("button", { name: "Build my syllabus" }));
    expect(navigate).toHaveBeenCalledWith("/syllabus");
  });

  it("says so when a request fails", async () => {
    serve({});
    render(<IntakeView navigate={vi.fn()} />);
    expect(await screen.findByRole("alert")).toBeInTheDocument();
  });
});

describe("SyllabusView", () => {
  const unit = (id: string, title: string, status: string, tier: string, done = false) =>
    ({ id, title, summary: "", kind: "reading", tier, depth: "", depths: tier ? ["intro"] : [], status, done });
  const mod = (id: string, title: string, units: unknown[], gap = "", focus = false) => ({
    id, ref: `ds/${id}`, title, focus, units, gap,
    assigned: 1, done: 0, practice: { flashcards: 12, questions: 0, problems: 3 },
  });
  const subject = {
    subject: "ds", title: "Data Science", tier: "foundations", source: "test", open: ["intro"],
    practice: { flashcards: ["intro"], quizzes: ["choice"], labs: ["intro"], drills: ["easy"], reading: "overview" },
    modules: [
      mod("01-ml", "Classical ML", [
        unit("ds/01-ml/notes/trees", "Trees", "assigned", "foundations", true),
        unit("ds/01-ml/notes/boosting", "Boosting", "offered", "specialist"),
      ], "", true),
      mod("02-dl", "Deep Learning", [unit("ds/02-dl/notes/cnn", "CNNs", "nearest", "practitioner")], "nothing_at_tier"),
      mod("03-ts", "Time Series", [unit("ds/03-ts/notes/arima", "ARIMA", "untiered", "")], "untiered"),
    ],
    assigned: 1, done: 1, offered: 2, untiered: 1,
  };

  it("sends a learner with no placement to the intake", async () => {
    serve({ "GET /api/syllabus": { intake: "none", subjects: [], gaps: [] } });
    render(<SyllabusView />);
    expect(await screen.findByRole("link", { name: "Find your starting point" })).toHaveAttribute("href", "#/intake");
  });

  it("lists assigned notes first, folds the rest away, and names each gap", async () => {
    serve({ "GET /api/syllabus": { intake: "done", subjects: [subject], gaps: [] } });
    render(<SyllabusView />);
    expect(await screen.findByRole("heading", { name: "Data Science: Foundations" })).toBeInTheDocument();
    expect(screen.getByText(/1 of 1 notes done/)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Trees" })).toHaveAttribute("href", "#/courses/ds/01-ml/notes/trees");
    expect(screen.getByText("Your focus")).toBeInTheDocument();
    expect(screen.getByText("Done")).toBeInTheDocument();
    expect(screen.getAllByText("Practice: 12 flashcards, 3 worked problems.")).toHaveLength(3);

    const deeper = screen.getByText("Go deeper (1)").closest("details");
    expect(deeper).not.toHaveAttribute("open");
    expect(within(deeper as HTMLElement).getByRole("link", { name: "Boosting" })).toBeInTheDocument();

    expect(screen.getByText("Nearest")).toBeInTheDocument();
    expect(screen.getByText(/Nothing is written at your tier here yet/)).toBeInTheDocument();
    expect(screen.getByText(/not sorted by tier yet, so all of them are offered/)).toBeInTheDocument();
    await waitFor(() => expect(screen.getByText("Notes (1)").closest("details")).toHaveAttribute("open"));
  });

  it("lists a background note with the assigned ones, tagged with what needs it", async () => {
    const background = { ...unit("py/01-a/notes/syntax", "Syntax", "background", "practitioner"), neededBy: ["ds/01-ml/notes/trees"] };
    const ml = mod("01-ml", "Classical ML", [background, unit("ds/01-ml/notes/trees", "Trees", "assigned", "foundations")]);
    serve({ "GET /api/syllabus": { intake: "done", subjects: [{ ...subject, modules: [ml] }], gaps: [] } });
    render(<SyllabusView />);
    const tag = await screen.findByText("Background");
    expect(tag).toHaveAttribute("title", "Needed by ds/01-ml/notes/trees");
    expect(screen.getByRole("link", { name: "Syntax" }).closest("details")).toBeNull();
  });
});
