---
title: AutoScientists Self-Organizing Teams
tags: [harness, pattern]
summary: "AutoScientists runs a decentralised team of research agents over a shared state with a noise-aware promotion gate; its gain over a single agent is domain-dependent and every removed mechanism hurts on at least one task."
updated: 2026-12-25
sources:
  - data/raw/papers/2026-11-06-gao-2026-autoscientists.md
  - data/raw/youtube/2026-12-11-anthropic-what-could-ai-help-us-discover-4b74400e.md
---

# AutoScientists Self-Organizing Teams

AutoScientists (Gao, Fang and Zitnik, a May 2026 preprint) replaces a single autoresearch agent with a team that organises itself: analysts and experiment agents read and write shared state, including a ledger of dead ends, and results are promoted only when they clear a noise-aware gate (the extraction describes a two-standard-deviation rule).

## Findings (self-reported)

- BioML-Bench, 24 tasks, Claude agents, 4 hours on one GPU per task (3 analysts, 6 experiment agents): 74.40% mean leaderboard percentile against 66.07% for a single-agent autoresearch loop. Drug discovery gained most (64.52 against 46.16, n=9); protein engineering was tied at 96.97; imaging differences were inside the standard error.
- nanochat: reached a validation bpb of about 0.978 in 34 experiments against 65 for the single agent (per experiment, not wall-clock). Starting from the team's own champion, it accepted 7 of 93 experiments while the single agent accepted none of 100; one run each.
- Seeded with a strong protein-fitness baseline, it found an extension that lifted average Spearman from 0.657 to 0.700 over 217 assays, tuned on one assay.
- Ablations on four tasks (one run per condition): removing analysts, cross-agent sharing or self-organisation each hurt somewhere, and the damaging component differed by task. Without shared state, five of six independent agents rediscovered the same first win within two experiments.
- Crew size is task-dependent; 14 agents was worse than 9 on every task tested.

## Limits

- Table S3 has a caption mismatch in the extraction.
- Run-to-run spread is moderate (nanochat final bpb SD 0.0010 over three runs; hERG SD 0.020).
- On BioML-Bench the other baselines are published figures from a different protocol (CPU only, eight hours); just the single-agent loop and Biomni were re-run under the team's setting.
- The 3.25x parallel speed-up is a projection, because agents actually ran one after another. Cost is also higher than the main text implies.

## Field report: a coordinator-and-sub-agents genome-mining setup (self-reported)

An Anthropic podcast episode (auto-captions, low confidence) describes its life sciences team's prototype for mining public DNA-sequence databases (self-reported). The captions confirm the shape, not the numbers.

- **Topology.** A scientist gives a high-level mission, such as "look through this protein family and report back". A coordinator agent runs the project. A planner agent nicknamed "the professor" decides how to chunk the problem and spawns sub-agents nicknamed "grad students", from hundreds to thousands depending on the task. Each has code execution, web search, downloads, and database and literature access.
- **Shared notes.** Agents leave notes for each other. In one example an agent found a bug in a tool the scientist had written and left a note telling the rest to use another tool. The speakers call this self-organisation (self-reported). Compare the shared ledger in the page above.
- **Escalation and ranking.** The leadership agents decide when to ask the human whether to continue, change direction or stop. The system writes many reports and ranks them by its own quality estimate. Humans then read the reports.
- **Finding.** After months of tuning, a run on reverse transcriptase enzymes surfaced a gene family that looked like a CRISPR-like repeat array next to a reverse transcriptase, about 21 hours after launch (self-reported). The agent noticed it while doing a different task and followed it up unprompted. The speakers say the agents checked the literature for novelty before surfacing it.
- **Mining the transcripts.** The agents wrote millions of words of reasoning. The scientist had a separate Claude instance search all agent transcripts for where the agents discussed the new family and how they reacted, which rebuilt the discovery path.
- **Replay check.** The scientist saved a log and rebooted the system with a narrower, easier framing. The agents re-found the family many times ("thousands" of replays, self-reported). The speakers say the original run found it partly by serendipity and was expensive, and that a re-run on narrower framing was needed to test repeatability. Reported hit rate: about 5% on older models against about 95% on the newest ones (self-reported; the model names in the captions are unconfirmed and left out).
- **Verification.** Humans re-checked the literature and inspected the gene family by hand before agreeing it was novel. Wet-lab tests in the company's own bio lab are under way. The function is not yet known, so no downstream value is established.

## See Also
- [[AI Scientist Automated Research Pipeline]] — related
- [[Multi-Agent Topology Patterns]] — prerequisite-for
- [[Long-Horizon Execution]] — prerequisite-for
- [[AiScientist File-as-Bus]] — alternative-to
- [[Harness Continual Learning]] — related
