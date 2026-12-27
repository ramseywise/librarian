import { useEffect, useState } from "react";
import { syllabusSchema, type Syllabus, type SyllabusModule, type SyllabusSubject, type SyllabusUnit } from "../../schemas/intake";
import { apiJson } from "../../utils/api";
import { pageTitle, useDocumentTitle } from "../courses/useDocumentTitle";
import { DEPTH_LABEL, TIER_LABEL, TIER_PATH, label } from "./labels";
import "./intake.css";

const GAP: Record<string, string> = {
  nothing_at_tier: "Nothing is written at your tier here yet, so the nearest note is shown.",
  untiered: "These notes are not sorted by tier yet, so all of them are offered.",
  empty: "This module has no notes yet.",
};

/** The caller's syllabus: per placed subject, the notes their tier assigns, then what else is offered. */
export function SyllabusView() {
  useDocumentTitle(pageTitle("My syllabus"));
  const [data, setData] = useState<Syllabus | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    apiJson(syllabusSchema, "/api/syllabus")
      .then((d) => !cancelled && setData(d))
      .catch((e: Error) => !cancelled && setError(e.message));
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="course-scroll course-page">
      <div className="course-page-inner course-page-inner--practice intake">
        <h1 className="course-page-title">My syllabus</h1>
        {error && <p className="intake-error" role="alert">{error}</p>}
        {!data && !error && <p>Loading…</p>}
        {data && data.subjects.length === 0 && (
          <>
            <p className="course-page-lede">
              {data.intake === "in_progress"
                ? "Your intake is under way. Finish it to get a syllabus."
                : "Answer a few questions and get a path through each subject that starts where you are."}
            </p>
            <a className="pill-btn pill-btn--accent" href="#/intake">{data.intake === "in_progress" ? "Continue" : "Find your starting point"}</a>
          </>
        )}
        {data && data.subjects.length > 0 && (
          <>
            <p className="course-page-lede">
              Built from your tier in each subject. <a href="#/intake">Change a tier or take the intake again.</a>
            </p>
            {data.subjects.map((s) => <Subject key={s.subject} subject={s} />)}
          </>
        )}
      </div>
    </div>
  );
}

function Subject({ subject: s }: { subject: SyllabusSubject }) {
  return (
    <section className="intake-card" aria-label={s.title}>
      <h2>{s.title}: {TIER_LABEL[s.tier]}</h2>
      <p>{TIER_PATH[s.tier]}</p>
      <p className="intake-hint">
        {s.done} of {s.assigned} notes done. Sections that start open: {s.open.map((d) => label(DEPTH_LABEL, d)).join(", ")}.
        {s.untiered > 0 && ` ${s.untiered} notes are not sorted by tier yet.`}
      </p>
      {s.modules.map((m) => <Module key={m.id} module={m} />)}
    </section>
  );
}

function Module({ module: m }: { module: SyllabusModule }) {
  const mine = m.units.filter((u) => u.status === "assigned" || u.status === "nearest" || u.status === "background");
  const rest = m.units.filter((u) => u.status === "offered" || u.status === "untiered");
  const practice = [
    m.practice.flashcards && `${m.practice.flashcards} flashcards`,
    m.practice.questions && `${m.practice.questions} questions`,
    m.practice.problems && `${m.practice.problems} worked problems`,
  ].filter(Boolean);
  return (
    <div className="syllabus-module">
      <h3>
        <a href={`#/courses/${m.ref}`}>{m.title}</a>
        {m.focus && <span className="syllabus-tag">Your focus</span>}
      </h3>
      {m.gap && <p className="intake-hint">{GAP[m.gap] ?? m.gap}</p>}
      {mine.length > 0 && <ul className="syllabus-units">{mine.map((u) => <Unit key={u.id} unit={u} />)}</ul>}
      {practice.length > 0 && <p className="intake-hint">Practice: {practice.join(", ")}.</p>}
      {rest.length > 0 && (
        <details open={mine.length === 0}>
          <summary>{mine.length === 0 ? "Notes" : "Go deeper"} ({rest.length})</summary>
          <ul className="syllabus-units">{rest.map((u) => <Unit key={u.id} unit={u} />)}</ul>
        </details>
      )}
    </div>
  );
}

function Unit({ unit: u }: { unit: SyllabusUnit }) {
  const tags = [u.tier && label(TIER_LABEL, u.tier), ...u.depths.map((d) => label(DEPTH_LABEL, d))].filter(Boolean);
  return (
    <li className={u.done ? "is-done" : undefined}>
      <a href={`#/courses/${u.id}`}>{u.title}</a>
      {u.done && <span className="syllabus-tag">Done</span>}
      {u.status === "nearest" && <span className="syllabus-tag">Nearest</span>}
      {u.status === "background" && (
        <span className="syllabus-tag" title={`Needed by ${(u.neededBy ?? []).join(", ")}`}>Background</span>
      )}
      {tags.length > 0 && <span className="intake-hint"> {tags.join(" · ")}</span>}
    </li>
  );
}
