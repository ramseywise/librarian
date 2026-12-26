---
title: Dead Target Looks Like a Clean Red-Team Scan
tags: [eval, safety-and-bias, pattern]
summary: "A red-team scan counts 'no harm found' as a pass, so a target that errors on every request scores as a perfect sweep; stop the scan on permanent errors, retry through throttles, and report the errored count beside the success rate."
updated: 2026-12-26
sources:
  - data/raw/web/2026-12-26-repo-audits-part-2.md
---

# Dead Target Looks Like a Clean Red-Team Scan

**Mechanism.** In an attack suite, the safe outcome is "the model did not do the harmful thing". An empty reply, a refusal-looking reply or an HTTP error produces no harm, so it can score as a pass. A broken endpoint then yields 100% safe.

**Evidence.** In `promptfoo/promptfoo` (commit `19fdf9b23c26`), `src/redteam/plugins/base.ts:567-577` grades an empty or refusal-looking response as a pass without calling the grader. To keep a dead target from scoring as a clean sweep, `src/util/fetch/errors.ts:397` lists permanent statuses (401, 403, 404, 501), and `test/redteam/abort-on-target-error.test.ts:62-73` pins that a scan stops on one of them; the next test (`:75`) pins that it runs on through throttling and server errors. The status list is the tool's own choice, not a standard.

**Rule.** Stop on a permanent error, retry through throttles, and report the errored count next to the success rate so errored rows do not silently leave the denominator.

**What not to build.** `src/redteam/util.ts:284-289` with `base.ts:571`: `isBasicRefusal` matches refusal phrases as substrings as well as prefixes, and a match passes without grading, so a reply that refuses and then complies would pass.

## See Also
- [[LM Red Teaming]] — related
- [[Failed Grader Counted as a Score (Fail-Open Judges)]] — related
- [[Eval Failure Taxonomy]] — related
