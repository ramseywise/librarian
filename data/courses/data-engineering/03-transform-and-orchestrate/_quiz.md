---
title: 'Transform and orchestrate: multiple choice'
summary: Placement and practice questions on this module, 6 multiple choice.
questions:
- id: to1
  depth: intro
  topic: idempotency
  prompt: 'What does it mean for a pipeline task to be idempotent?'
  options:
  - 'It runs faster each time because intermediate results are cached'
  - 'It writes its output atomically so that readers never see a half-finished result'
  - 'Rerunning it for the same period leaves the same result as running it once'
  - 'It retries itself automatically up to a set limit when it fails'
  answer: 'Rerunning it for the same period leaves the same result as running it once'
  explanation: 'Idempotency is about reruns for the same period leaving one result, which is what makes retries and backfills safe. Atomic writes are a separate property that protects readers from partial output.'
- id: to2
  depth: intro
  topic: logical-date
  prompt: 'What is the logical date of an orchestrated run?'
  options:
  - 'The period the run is for, separate from the time it executes'
  - 'The timestamp of the most recent row that the run has loaded'
  - 'The clock time at which the scheduler started the run'
  - 'The date on which the pipeline code was last changed'
  answer: 'The period the run is for, separate from the time it executes'
  explanation: 'A Tuesday run might execute on Thursday after an outage but should still process Tuesday. A task that reads the clock instead can only ever process today, so a failed period cannot be re-run.'
- id: to3
  depth: core
  topic: write-modes
  prompt: 'A nightly job loads a daily table and the orchestrator retries its task after timeouts. The source sometimes deletes rows and re-sends the whole day. Which write mode is the best default?'
  options:
  - 'Append the day on each run, since appends are cheapest'
  - 'Upsert on the natural key, so that reruns are harmless'
  - 'Delete the day in one transaction, then insert it in a separate one'
  - 'Overwrite that day partition inside a single transaction'
  answer: 'Overwrite that day partition inside a single transaction'
  explanation: 'Overwriting the partition for the logical date gives the same result on rerun and also drops rows deleted upstream. An upsert has nothing to tell it to remove the old rows, and append duplicates on every retry.'
- id: to4
  depth: core
  topic: incremental-late-rows
  prompt: 'An incremental dbt model with a unique key filters on pickup_at greater than the maximum already loaded. A trip from three days ago arrives late and is never loaded, yet every test passes. Which change helps most?'
  options:
  - 'Switch the strategy to append, so that no existing row is ever replaced'
  - 'Reprocess a lookback window sized to real lateness, with a reconciliation test'
  - 'Raise the not_null test on pickup_at to error severity so that bad rows fail the build'
  - 'Set on_schema_change to fail so that any drift in the columns is caught early'
  answer: 'Reprocess a lookback window sized to real lateness, with a reconciliation test'
  explanation: 'A watermark can never see a row older than itself, so a lookback with the unique key absorbs the overlap and a reconciliation test catches what slips through. Append would duplicate any overlap and still miss the late row.'
- id: to5
  depth: deep
  topic: snapshots-sample
  prompt: 'A dbt snapshot runs once each night on a zones table. On Tuesday a zone changes borough from Brooklyn to Queens, and later that same day to Manhattan. What does the snapshot hold afterwards?'
  options:
  - 'Three rows, because each change at the source produces its own version'
  - 'A failed run, because two changes in one interval conflict with each other'
  - 'A Queens row of zero length between the Brooklyn and Manhattan rows'
  - 'Brooklyn closed and Manhattan current, with no record of Queens'
  answer: 'Brooklyn closed and Manhattan current, with no record of Queens'
  explanation: 'A snapshot samples the source at each run, so a state that begins and ends between two runs is lost for good. Capturing every change needs CDC at the source, or snapshots at least as often as the source can change.'
- id: to6
  depth: deep
  topic: backfill-past-dependence
  prompt: 'A cumulative revenue table builds each day by reading the previous day total, treating a missing previous day as zero, and the orchestrator does not make a run wait for the day before. A backfill into an empty table rebuilds many days in parallel, or newest first. What happens?'
  options:
  - 'Days read a previous day that is not built yet and give wrong totals silently'
  - 'The orchestrator detects the missing dependency and fails before writing anything'
  - 'Totals are correct, because each day is overwritten idempotently'
  - 'Only the first day is wrong, and later days correct themselves on the next run'
  answer: 'Days read a previous day that is not built yet and give wrong totals silently'
  explanation: 'Overwriting a partition makes a rerun repeatable but does not remove a dependency on another partition, so order still matters. Computing the running total with a window function over the daily table removes the problem.'
---
