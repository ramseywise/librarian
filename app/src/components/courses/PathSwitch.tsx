import type { PathView } from "./myPath";

/** Two chips: the learner's own path, or the whole catalog. */
export function PathSwitch({ view, onChange }: { view: PathView; onChange: (view: PathView) => void }) {
  const chip = (value: PathView, label: string, title: string) => (
    <button
      onClick={() => onChange(value)}
      aria-pressed={view === value}
      title={title}
      className={`filter-chip${view === value ? " is-active" : ""}`}
    >
      {label}
    </button>
  );
  return (
    <div className="practice-filters path-switch" role="group" aria-label="What to list">
      {chip("path", "My path", "What your tier assigns, and the background it needs")}
      {chip("all", "Everything", "The whole catalog")}
    </div>
  );
}
