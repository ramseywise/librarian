# Third-party material

What this tree copied from other people, recorded so its origin and licence are not lost. Lesson text cites its own
sources in frontmatter or in a module's `references`. This file covers only lab and practice material that was
**copied in**, and it does not grant any rights in that material. Each licensed folder keeps its own `LICENSE`.
The repo's own licences (MIT for code, CC BY 4.0 for content) do not apply to anything listed here.

## Licensed labs and data

| Path | Upstream | Licence | What's here |
|---|---|---|---|
| `programming/typescript/practice/typescript-exercises/` | https://github.com/typescript-exercises/typescript-exercises | MIT | 15 exercises with solutions. Patches for TypeScript 7 are listed in its `NOTICE.md` |
| `programming/typescript/practice/type-challenges/` | https://github.com/type-challenges/type-challenges | MIT | 26 easy and medium challenges with their test cases. The solutions are written here |
| `programming/sql/practice/data/survey.db` | https://github.com/swcarpentry/sql-novice-survey | CC-BY 4.0 | The Antarctic survey database (8 KB) |
| `programming/sql/practice/data/clubdata.sql` | https://pgexercises.com/ | CC BY-SA 3.0 | PGExercises club data converted from Postgres to SQLite. `clubdata.db` is built from it and gitignored |
| `data-analytics/01-python-for-data-analysis/practice/mckinney/` | https://github.com/wesm/pydata-book (`2nd-edition`) | MIT (code) | Chapter lessons from the book's notebooks. The datasets (~240 MB) are not copied |
| `generative-ai/09-llms-from-scratch/practice/nn-zero-to-hero/` | https://github.com/karpathy/nn-zero-to-hero | MIT, (c) 2022 Andrej Karpathy | Lecture code (micrograd, makemore, nanoGPT). The 1.1 MB `input.txt` files are not copied, see `README-data.txt` there |
| `generative-ai/07-agentic-applications/practice/deep-research-bot/` | https://github.com/morganmcg1/deep-research-bot | Apache-2.0 | Deep research agent lab, with its `LICENSE` |
| `generative-ai/07-agentic-applications/practice/deep-research-bench/` | https://github.com/Ayanami0730/deep-research-bench | Apache-2.0 | DeepResearch Bench evaluation code, with its `LICENSE`. A contact address in its README was removed |
| `generative-ai/05-rl/practice/01-q-learning-treasure-hunt/` | https://github.com/bojieli/ai-agent-book (Bojie Li, *AI Agents in Depth*, Experiment 7-1) | Apache-2.0 | Game environment, tabular Q-learning agent and training script, trimmed and edited. `LICENSE` is the standard Apache-2.0 text and `NOTICE` records the attribution |
| `generative-ai/05-rl/practice/02-grpo-toy-loop/` | https://github.com/rasbt/reasoning-from-scratch (Sebastian Raschka, *Build a Reasoning Model (From Scratch)*, commit `4a4323645967`) | Apache-2.0 | A numpy rewrite of the chapter 6 group-advantage loss on a toy policy, with its own tests. `LICENSE` is the upstream text and `NOTICE` records the attribution |
| `generative-ai/05-rl/practice/03-grpo-collapsed-log/` | https://github.com/rasbt/reasoning-from-scratch (Sebastian Raschka, `ch07/02_logs/7_5_plus_kl_metrics.csv`, commit `4a4323645967`) | Apache-2.0 | Rows 1-110 of one committed GRPO metrics log, unchanged, and a short script that reads it. `LICENSE` is the upstream text and `NOTICE` records the attribution |

**Paraphrased, not vendored:** Charles Severance's *Python for Everybody* (CC BY-NC-SA 3.0) and the TypeScript Handbook
(CC-BY 4.0). No book text, slides or `mbox` data files are copied. The sample e-mail addresses in the regex exercises
are made up.

## Not cleared: no licence covers these

A repository with no licence grants no right to copy or redistribute it. Copied material from one goes in this table until
it is rewritten from scratch, moved to the gitignored `private/` tree, or cleared with its owner. The table is empty now.

`Files` is the number of tracked files in the folder. It may only go down: `tests/core/test_third_party.py` fails when an
uncleared folder grows or when a listed folder is missing.

| Path | Files | Upstream | What's here | Status |
|---|---|---|---|---|

## Kept for now: figures with their source cited

Figures copied as files. On 2026-12-26 the owner decided to keep these nine PNGs, each with its source cited here and
in the caption wherever a lesson shows the figure (the 28 redrawn SVG figures left the table the same day, see below).
Citing a source is attribution, not permission: no licence text is copied beside these files, so the MIT terms of the
DAIR row are not met, and the two rows with no licence are not cleared. A figure that is redrawn here cites its source in
the caption and leaves this table.

`Files` is the number of tracked files whose path contains `Path`. It may only go down
(`tests/core/test_third_party.py`).

Left this table on 2026-12-26: the 28 SVG figures from Bojie Li, *AI Agents in Depth*
(https://github.com/bojieli/ai-agent-book, Apache-2.0), formerly under `<module>/assets/images/ai-agent-book/`. Each was
redrawn here with its own layout and wording, the copies were removed, and each caption cites the book figure it follows.

| Path | Files | Source | Licence found | Decision |
|---|---|---|---|---|
| `ai-engineering/01-prompt-engineering/assets/notes/images/img/` | 3 | DAIR.AI, *Prompt Engineering Guide*, https://github.com/dair-ai/Prompt-Engineering-Guide (`img/`) | MIT, Copyright (c) 2022 DAIR.AI | Kept, cited (owner, 2026-12-26). Byte-identical PNGs. Two are shown in lessons from the local mirror's copies, captioned with the source: `task-planner-agent.png` in prompt-engineering note 06, `chat-mode.png` in note 11. `sky.png` is shown nowhere |
| `ai-engineering/05-graph-engineering/assets/notebooks/knowledge-graphs-for-rag/images/` | 4 | DeepLearning.AI and Neo4j, short course *Knowledge Graphs for RAG* (Kollegger, 2024), https://www.deeplearning.ai/short-courses/knowledge-graphs-rag/ | None found; the site's terms of use forbid copying | Kept, cited (owner, 2026-12-26). Course slide images. No lesson or notebook shows them, so this row is their only citation |
| `ai-engineering/04-loop-engineering/assets/images/anthropic-` | 2 | AI Builder Club, "Loop engineering: the Anthropic playbook" (2026), https://www.aibuilderclub.com/blog/loop-engineering-anthropic-playbook | None found; the page says all rights reserved | Kept, cited (owner, 2026-12-26). The site's own diagrams, not Anthropic's. Both are shown in loop-engineering note 01, and the agent loop on its deck, from the local mirror's copies, each captioned with the source |

## Rewritten here: do not copy from these again

Earlier versions of these folders held text or code that no licence covers: the repositories have none, or, for `dsa/`, the
problem statements derived from LeetCode, which the repository's MIT licence does not reach. It was replaced on 2026-12-17.
A lesson that names one of these upstreams as its `url:`, or says it was adapted from one, fails the test.

Overlap is the share of 8-word sequences that also appear in the upstream, before and after.

| Path | Former upstream | Overlap | How it was replaced |
|---|---|---|---|
| `programming/drills/coding/algorithms/` | https://github.com/alexeygrigorev/ai-engineering-gym | 64% → under 0.1% | 89 drills written from the problem title and topic: new prompts, tests, hints, solutions and notes |
| `programming/drills/coding/implementation/` | https://github.com/alexeygrigorev/ai-engineering-gym | 81% → under 0.1% | 4 drills written the same way |
| `programming/drills/coding/ml-coding/` | https://github.com/alexeygrigorev/ai-engineering-gym | 42% → under 0.1% | 6 drills written the same way; the other 3 were original |
| `programming/drills/python/advanced/` | https://github.com/gostak-dd/fifty-advanced-python-concepts | 69% → under 0.1% | Five new handbook pages with their own examples; the old ones were deleted |
| `programming/drills/coding/dsa/` | https://github.com/dileeppandey/hello-interview | copied whole → 0.5% against our old copy: stock phrases and link addresses | All 194 files written from the problem title and topic. The folder layout and choice of problems still follow the upstream, so its MIT `LICENSE` ((c) 2019 Dileep Pandey) stays alongside as credit |
| `interviewing/` | https://github.com/alexeygrigorev/ai-engineering-gym, https://github.com/alexeygrigorev/ai-engineering-field-guide, https://github.com/alexeygrigorev/ai-system-design-interview-studio | 0.2% → generic phrases only | The closest passages in `interviewing/rounds/` were reworded |

The exercise in `programming/drills/coding/problems/property-search/` came from an unknown source. Its prompts and code are
new, and the code is in the repository.

## Papers and books

PDFs are kept privately for personal study and are not redistributed. The repository tracks citations, notes written from
the reading, and short extractions in `scripts/papers/extractions/`, never the PDF.
