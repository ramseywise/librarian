/** A shuffled copy of `items` (Fisher-Yates). Quiz options are shuffled for display: the answer is
 *  an option's text, so the order in the file carries nothing a learner should see. */
export function shuffled<T>(items: readonly T[]): T[] {
  const out = [...items];
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}
