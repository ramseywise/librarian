import { useCallback, useMemo, useState } from "react";
import type { SyllabusSubject } from "../schemas/intake";
import { readView, writeView, type PathView } from "../components/courses/myPath";
import { useSyllabus } from "./useCourses";

/**
 * The learner's syllabus subjects by id, and the stored "My path / Everything" choice.
 * Signed out or not placed: no subjects, so every page lists everything and shows no switch.
 */
export function usePathView(): {
  subjects: Map<string, SyllabusSubject>;
  view: PathView;
  setView: (view: PathView) => void;
} {
  const { data } = useSyllabus();
  const [view, setViewState] = useState<PathView>(readView);
  const setView = useCallback((next: PathView) => {
    writeView(next);
    setViewState(next);
  }, []);
  const subjects = useMemo(() => new Map((data?.subjects ?? []).map((s) => [s.subject, s])), [data]);
  return { subjects, view, setView };
}
