---
title: 'Ingest and modelling: multiple choice'
summary: Placement and practice questions on this module, 7 multiple choice.
questions:
- id: im1
  depth: intro
  topic: data-contracts
  prompt: 'What does a data contract cover that a schema on its own does not?'
  options:
  - 'The query engine and storage layout used to hold the data at rest'
  - 'Which users may read each column, enforced by access control lists'
  - 'Meaning, quality rules, service levels and ownership, beyond structure'
  - 'The retry and backoff settings that a loader uses when a file is missing'
  answer: 'Meaning, quality rules, service levels and ownership, beyond structure'
  explanation: 'A contract agrees structure, semantics, quality, service levels, ownership and grain between producer and consumer. A schema alone cannot catch dollars silently becoming cents.'
- id: im2
  depth: intro
  topic: fact-grain
  prompt: 'In dimensional modelling, what does the grain of a fact table declare?'
  options:
  - 'What one row of the fact table represents, such as a single trip'
  - 'How many rows the fact table is expected to hold once fully loaded'
  - 'The number of dimension tables that a typical query joins to the fact'
  - 'The level of precision stored for each numeric measure, such as cents'
  answer: 'What one row of the fact table represents, such as a single trip'
  explanation: 'The grain states what a row is, and it is chosen before the dimensions and facts. The row count and the measure precision are consequences or details, not the grain.'
- id: im3
  depth: core
  topic: unknown-dimension-row
  prompt: 'While loading a trips fact, some rows carry a zone key with no match in the zone dimension. An inner join would drop them and totals would stop reconciling with the source. What is the standard handling?'
  options:
  - 'Drop them and record the count in a log for later review'
  - 'Leave the foreign key null and let each report decide how to treat it'
  - 'Move them to a quarantine table and exclude them from the fact'
  - 'Left join, pointing unmatched rows at an Unknown row such as key -1'
  answer: 'Left join, pointing unmatched rows at an Unknown row such as key -1'
  explanation: 'Mapping orphans to an Unknown row keeps every source row in the fact, so totals still reconcile. Dropping or quarantining them removes revenue from the fact, and null keys are lost by later inner joins.'
- id: im4
  depth: core
  topic: stop-or-quarantine
  prompt: 'A data contract says a batch with more than 1% null zone values is to be treated as suspect as a whole. Today 2.9% of the rows in the batch have a null zone. What should the load do?'
  options:
  - 'Stop the load, because the batch as a whole is suspect'
  - 'Quarantine the null rows with a reason and load the remaining rows as normal'
  - 'Load everything and flag the nulls on a dashboard for the next review'
  - 'Replace the nulls with the most common zone so that the batch can load'
  answer: 'Stop the load, because the batch as a whole is suspect'
  explanation: 'A null rate well over the agreed threshold points to a problem upstream, so the whole batch is stopped. Quarantining a reasoned row at a time fits isolated bad rows, not a systemic rate like this.'
- id: im5
  depth: core
  topic: grain-fan-out
  prompt: 'A fact table has one row per trip. An analyst joins it to a toll table with two rows for each tolled trip, sums the fare, and revenue comes out about 8% above the source. What is the cause and the fix?'
  options:
  - 'The join is an inner join that drops tolled trips, so switch it to a left join'
  - 'Trip rows are duplicated by surrogate keys that were generated twice, so regenerate the keys'
  - 'The toll table has a finer grain and repeats trips, so roll it up per trip first'
  - 'Fares are non-additive across rows, so compute an average of the per-row fares instead'
  answer: 'The toll table has a finer grain and repeats trips, so roll it up per trip first'
  explanation: 'Joining a finer-grain table repeats each trip row once per toll row, which inflates the sum. A left join keeps the same repeated rows, so it does not help; test key uniqueness after joins.'
- id: im6
  depth: deep
  topic: one-big-table-tradeoffs
  prompt: 'A team replaces a star schema with one wide table stored as Parquet. Which cost of the wide table still applies despite columnar compression?'
  options:
  - 'Repeated dimension values no longer compress, so the file ends up far larger than the star'
  - 'A zone label change rewrites every row carrying it, and history freezes at build time'
  - 'BI tools cannot aggregate a table that has no separate dimension tables'
  - 'Queries get slower because they now join across many more tables'
  answer: 'A zone label change rewrites every row carrying it, and history freezes at build time'
  explanation: 'A label change touches every row that repeats the label, where the star changes one row, and the wide table records attributes as they were at build time. Columnar storage compresses the repeated values well, which is why the wide table is viable at all.'
- id: x11
  depth: deep
  topic: cdc-replay-tombstones
  prompt: 'A CDC consumer is at-least-once. It stores with each row the log position of the last change applied, and skips events that are not newer. But when it applies a delete it removes the key completely. After a crash it replays the log from an earlier offset. What goes wrong, and what fixes it?'
  options:
  - 'An old update for a deleted key is applied again and the row returns, so keep each deleted key with its position'
  - 'Replayed deletes fail on keys that are missing and halt the load, so make a delete of an absent key a no-op'
  - 'Rows updated twice have their fares counted twice, so switch the merge to add up the value from each event'
  - 'Events arrive out of order across partitions, so switch to a watermark query on the updated_at column'
  answer: 'An old update for a deleted key is applied again and the row returns, so keep each deleted key with its position'
  explanation: 'With the key and its position gone, nothing says a newer change removed the row, so a replayed older update looks new and inserts it again. Keeping a tombstone with the delete position makes the replay a no-op. A watermark query cannot see deletes at all.'
  lesson: data-engineering/02-ingest-and-modelling/notes/01-ingest
---
