import { useCallback, useEffect, useState } from "react";
import {
  intakeStateSchema, placementListSchema, placementsSchema,
  type IntakeBlock, type IntakeState, type Placement, type Placements, type Tier,
} from "../../schemas/intake";
import { apiJson, postJson } from "../../utils/api";
import { shuffled } from "../../utils/shuffle";
import { pageTitle, useDocumentTitle } from "../courses/useDocumentTitle";
import { EXPERIENCE_LABEL, GOAL_LABEL, ROLE_LABEL, TIER_LABEL, TIER_PATH, TIERS, label } from "./labels";
import "./intake.css";

const DONT_KNOW = "\u0000dont-know";

/** The intake: a profile, then two short blocks of questions per subject, then the tier each subject
 *  suggests. Answers are graded on the server; nothing shown before the end carries a key. */
export function IntakeView({ navigate }: { navigate: (path: string) => void }) {
  useDocumentTitle(pageTitle("Find your starting point"));
  const [state, setState] = useState<IntakeState | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [retaking, setRetaking] = useState(false);

  useEffect(() => {
    let cancelled = false;
    apiJson(intakeStateSchema, "/api/intake")
      .then((s) => !cancelled && setState(s))
      .catch((e: Error) => !cancelled && setError(e.message));
    return () => {
      cancelled = true;
    };
  }, []);

  const run = useCallback(async (call: () => Promise<IntakeState>) => {
    try {
      setState(await call());
      setRetaking(false);
      setError(null);
    } catch (e) {
      setError((e as Error).message);
    }
  }, []);

  let body = <p>Loading…</p>;
  if (state) {
    if (state.block) {
      const title = state.offered.find((o) => o.subject === state.block?.subject)?.title ?? state.block.subject;
      body = (
        <Block
          key={`${state.block.subject}-${state.block.block}`}
          block={state.block}
          title={title}
          onSubmit={(answers) => run(() => postJson(intakeStateSchema, "/api/intake/answers", { answers }))}
        />
      );
    } else if (state.state === "done" && !retaking) {
      body = <Results state={state} onRetake={() => setRetaking(true)} onSyllabus={() => navigate("/syllabus")} />;
    } else {
      body = <ProfileForm state={state} onSubmit={(p) => run(() => postJson(intakeStateSchema, "/api/intake/profile", p))} />;
    }
  }

  return (
    <div className="course-scroll course-page">
      <div className="course-page-inner course-page-inner--practice intake">
        <h1 className="course-page-title">Find your starting point</h1>
        {error && <p className="intake-error" role="alert">{error}</p>}
        {body}
      </div>
    </div>
  );
}

function ProfileForm({ state, onSubmit }: { state: IntakeState; onSubmit: (profile: unknown) => void }) {
  const [role, setRole] = useState("");
  const [goal, setGoal] = useState("");
  const [experience, setExperience] = useState<Record<string, string>>({});
  const [untested, setUntested] = useState<Set<string>>(new Set());
  const [hours, setHours] = useState("");
  const [experienceText, setExperienceText] = useState("");
  const [interestsText, setInterestsText] = useState("");
  const subjects = Object.keys(experience);
  const ready = role && goal && subjects.length > 0;

  const toggle = (subject: string) =>
    setExperience((e) => {
      const { [subject]: had, ...rest } = e;
      return had ? rest : { ...e, [subject]: state.choices.experience[0] };
    });

  return (
    <form
      className="intake-form"
      onSubmit={(e) => {
        e.preventDefault();
        const n = Number.parseInt(hours, 10);
        onSubmit({
          role, goal, subjects, experience,
          untested: subjects.filter((s) => untested.has(s)),
          hoursPerWeek: Number.isFinite(n) && n > 0 ? n : null,
          experienceText, interestsText,
        });
      }}
    >
      <p className="course-page-lede">
        About two minutes on you, then eight short questions for each subject you choose. The result is a
        suggestion you can change at any time, and nothing is ever locked.
      </p>
      <Choice legend="What do you do?" name="role" options={state.choices.roles} labels={ROLE_LABEL} value={role} onChange={setRole} />
      <Choice legend="What do you want from the course?" name="goal" options={state.choices.goals} labels={GOAL_LABEL} value={goal} onChange={setGoal} />

      <fieldset>
        <legend>Which subjects, and how well do you know each?</legend>
        {state.offered.map((o) => (
          <div key={o.subject} className="intake-subject">
            <label>
              <input type="checkbox" checked={o.subject in experience} onChange={() => toggle(o.subject)} /> {o.title}
            </label>
            {o.subject in experience && (
              <>
                <select
                  aria-label={`Experience with ${o.title}`}
                  value={experience[o.subject]}
                  onChange={(e) => setExperience((x) => ({ ...x, [o.subject]: e.target.value }))}
                >
                  {state.choices.experience.map((x) => <option key={x} value={x}>{label(EXPERIENCE_LABEL, x)}</option>)}
                </select>
                {o.testable ? (
                  <label className="intake-hint">
                    <input
                      type="checkbox"
                      checked={untested.has(o.subject)}
                      onChange={() => setUntested((u) => {
                        const next = new Set(u);
                        if (!next.delete(o.subject)) next.add(o.subject);
                        return next;
                      })}
                    /> Skip the questions
                  </label>
                ) : (
                  <span className="intake-hint">No questions yet: placed from your goal.</span>
                )}
              </>
            )}
          </div>
        ))}
      </fieldset>

      <label className="intake-field">
        Hours a week you can give (optional)
        <input type="number" min={1} max={80} value={hours} onChange={(e) => setHours(e.target.value)} />
      </label>
      <label className="intake-field">
        What have you built or worked on? (optional)
        <textarea maxLength={2000} rows={3} value={experienceText} onChange={(e) => setExperienceText(e.target.value)} />
      </label>
      <label className="intake-field">
        What do you most want to learn? (optional)
        <textarea maxLength={2000} rows={3} value={interestsText} onChange={(e) => setInterestsText(e.target.value)} />
      </label>
      <p className="intake-hint">
        The two text answers are stored with your profile and sent once to the model that answers chat, to
        put the modules you ask about first.
      </p>
      <button type="submit" className="pill-btn pill-btn--accent" disabled={!ready}>Start</button>
    </form>
  );
}

function Choice({ legend, name, options, labels, value, onChange }: {
  legend: string; name: string; options: string[]; labels: Record<string, string>; value: string; onChange: (v: string) => void;
}) {
  return (
    <fieldset>
      <legend>{legend}</legend>
      {options.map((o) => (
        <label key={o} className="intake-option">
          <input type="radio" name={name} value={o} checked={value === o} onChange={() => onChange(o)} /> {label(labels, o)}
        </label>
      ))}
    </fieldset>
  );
}

function Block({ block, title, onSubmit }: {
  block: IntakeBlock; title: string; onSubmit: (answers: { key: string; choice: string | null; ms: number }[]) => void;
}) {
  const [picked, setPicked] = useState<Record<string, string>>({});
  const [started] = useState(() => Date.now());
  // Shuffled once per block, as the quiz view does: the file's option order is not a hint.
  const [order] = useState(() => Object.fromEntries(block.questions.map((q) => [q.key, shuffled(q.options)])));
  const ready = block.questions.every((q) => q.key in picked);
  return (
    <form
      className="intake-form"
      onSubmit={(e) => {
        e.preventDefault();
        // One time for the block, shared out: the questions are answered on one screen.
        const ms = Math.min(3_600_000, Math.round((Date.now() - started) / Math.max(1, block.questions.length)));
        onSubmit(block.questions.map((q) => ({ key: q.key, choice: picked[q.key] === DONT_KNOW ? null : picked[q.key], ms })));
      }}
    >
      <h2>{title}: part {block.block} of 2</h2>
      <p className="intake-hint">"I don't know" is a useful answer: a guess that lands places you too high.</p>
      {block.questions.map((q, i) => (
        <fieldset key={q.key}>
          <legend>{i + 1}. {q.prompt}</legend>
          {[...(order[q.key] ?? q.options), DONT_KNOW].map((o) => (
            <label key={o} className="intake-option">
              <input
                type="radio"
                name={q.key}
                checked={picked[q.key] === o}
                onChange={() => setPicked((p) => ({ ...p, [q.key]: o }))}
              /> {o === DONT_KNOW ? "I don't know" : o}
            </label>
          ))}
        </fieldset>
      ))}
      <button type="submit" className="pill-btn pill-btn--accent" disabled={!ready}>Continue</button>
    </form>
  );
}

function Results({ state, onRetake, onSyllabus }: { state: IntakeState; onRetake: () => void; onSyllabus: () => void }) {
  const [data, setData] = useState<Placements | null>(null);
  const [error, setError] = useState<string | null>(null);
  const titles = Object.fromEntries(state.offered.map((o) => [o.subject, o.title]));

  useEffect(() => {
    let cancelled = false;
    apiJson(placementsSchema, "/api/placement")
      .then((d) => !cancelled && setData(d))
      .catch((e: Error) => !cancelled && setError(e.message));
    return () => {
      cancelled = true;
    };
  }, []);

  async function choose(subject: string, tier: Tier) {
    try {
      const { placements } = await apiJson(placementListSchema, `/api/placement/${encodeURIComponent(subject)}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tier }),
      });
      setData((d) => d && { ...d, placements });
      setError(null);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  if (error && !data) return <p className="intake-error" role="alert">{error}</p>;
  if (!data) return <p>Loading…</p>;
  const canRetake = !state.retakeAt || new Date(state.retakeAt) <= new Date();
  return (
    <div className="intake-results">
      <p className="course-page-lede">A suggested path for each subject. Change any of them; every path can open everything.</p>
      {error && <p className="intake-error" role="alert">{error}</p>}
      {state.interests?.interpreted && state.interests.restatement && (
        <p className="intake-hint">What we understood you want to learn: {state.interests.restatement}</p>
      )}
      {data.placements.map((p) => (
        <PlacementCard key={p.subject} placement={p} title={titles[p.subject] ?? p.subject} onChoose={(t) => void choose(p.subject, t)} />
      ))}
      <div className="intake-actions">
        <button className="pill-btn pill-btn--accent" onClick={onSyllabus}>Build my syllabus</button>
        {canRetake ? (
          <button className="pill-btn" onClick={onRetake}>Take it again</button>
        ) : (
          <span className="intake-hint">You can take it again from {new Date(state.retakeAt ?? "").toLocaleDateString()}.</span>
        )}
      </div>
      {data.review.length > 0 && (
        <details className="intake-review">
          <summary>The questions, with answers</summary>
          <ol>
            {data.review.map((r, i) => (
              <li key={i}>
                <p>{r.prompt}</p>
                <p className="intake-hint">
                  {r.result === "right" ? "You had this one. " : r.result === "wrong" ? "Not this time. " : "You said you did not know. "}
                  Answer: {r.answer}
                </p>
                {r.explanation && <p className="intake-hint">{r.explanation}</p>}
              </li>
            ))}
          </ol>
        </details>
      )}
    </div>
  );
}

function PlacementCard({ placement: p, title, onChoose }: { placement: Placement; title: string; onChoose: (tier: Tier) => void }) {
  return (
    <section className="intake-card" aria-label={title}>
      <h2>{title}: {TIER_LABEL[p.chosen]}</h2>
      <p>{TIER_PATH[p.chosen]}</p>
      <p className="intake-hint">
        {p.source === "goal" && "Placed from your goal: this subject was not tested. "}
        {p.source === "override" && `Your choice; the suggestion was ${TIER_LABEL[p.suggested]}. `}
        {p.borderlineWith && `Your answers sit between ${TIER_LABEL[p.suggested]} and ${TIER_LABEL[p.borderlineWith]}. `}
        {p.selfRating && `You rated yourself: ${label(EXPERIENCE_LABEL, p.selfRating).toLowerCase()}.`}
      </p>
      <div className="intake-tiers" role="group" aria-label={`Path for ${title}`}>
        {TIERS.map((t) => (
          <button key={t} className={`pill-btn${t === p.chosen ? " pill-btn--accent" : ""}`} aria-pressed={t === p.chosen} onClick={() => onChoose(t)}>
            {TIER_LABEL[t]}
          </button>
        ))}
      </div>
    </section>
  );
}
