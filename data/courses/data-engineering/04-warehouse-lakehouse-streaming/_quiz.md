---
title: 'Warehouse, lakehouse and streaming: multiple choice'
summary: Placement and practice questions on this module, 6 multiple choice.
questions:
- id: wl1
  depth: intro
  topic: lakehouse-purpose
  prompt: 'Which problem is the lakehouse design mainly meant to solve?'
  options:
  - 'Parquet files cannot be read by more than one engine at the same time'
  - 'Warehouses cannot run SQL aggregations over very large tables at all'
  - 'A lake plus a copied warehouse means duplicate data and a stale warehouse'
  - 'Streaming systems cannot deliver messages in the order that they were sent'
  answer: 'A lake plus a copied warehouse means duplicate data and a stale warehouse'
  explanation: 'The two-tier design keeps data twice and the warehouse is at least one ETL step behind the lake. The lakehouse puts a transactional metadata layer over the open files so one copy serves many engines.'
- id: wl2
  depth: intro
  topic: table-format-purpose
  prompt: 'What does a table format such as Delta Lake or Iceberg add to a bucket of Parquet files?'
  options:
  - 'An ordered log naming the live files, so a commit is one atomic step'
  - 'A query engine that runs SQL without any other software'
  - 'A proprietary file layout that replaces Parquet for faster scans'
  - 'Row-level locks held in the object store while a writer works'
  answer: 'An ordered log naming the live files, so a commit is one atomic step'
  explanation: 'The table becomes a list of files rather than a directory, so files not named in the log do not exist to readers. The data files stay as ordinary immutable Parquet and no locks are held.'
- id: wl3
  depth: core
  topic: reading-past-the-log
  prompt: 'A delete was committed on a Delta table, but its old Parquet files have not been vacuumed. An analyst reads the table in DuckDB with a glob over the directory of Parquet files. What do they see?'
  options:
  - 'The right count, because a commit removes replaced files straight away'
  - 'An error, because the files and the log disagree with each other'
  - 'Too few rows, because the glob skips files that are still marked live'
  - 'Deleted rows reappear, because the glob ignores the log'
  answer: 'Deleted rows reappear, because the glob ignores the log'
  explanation: 'The log decides which files are live, and a glob reads every file including the ones the log no longer references. There is no error, so readers must go through the log or catalog.'
- id: wl4
  depth: core
  topic: bytes-scanned
  prompt: 'A dashboard runs SELECT * over a large BigQuery table, partitioned by date, on on-demand pricing every 15 minutes and the bill is high. Which change cuts the bytes billed most directly?'
  options:
  - 'Add LIMIT 100 so that the query stops after the first rows it finds'
  - 'Name only the columns needed and filter on the date'
  - 'Leave the table untouched so that it moves to the long-term storage rate'
  - 'Buy a capacity reservation with more slots'
  answer: 'Name only the columns needed and filter on the date'
  explanation: 'On-demand billing counts bytes scanned, and columnar storage reads only named columns while a partition filter removes whole partitions. LIMIT does not change the data read on a non-clustered table.'
- id: wl5
  depth: deep
  topic: copy-on-write-vs-merge-on-read
  prompt: 'Each commit updates about 1% of the rows of a 1 TB table made of equal 1 GB files, and the updated rows are spread uniformly at random. Which write path suits, and why?'
  options:
  - 'Copy on write, because readers pay no merge cost and only changed files are rewritten'
  - 'Merge on read, because it removes any need for compaction later'
  - 'Merge on read, because random updates touch nearly every file'
  - 'Copy on write, because a small share of files holds the changed rows'
  answer: 'Merge on read, because random updates touch nearly every file'
  explanation: 'Uniformly random updates land in almost every file, so copy on write would rewrite close to the whole terabyte per commit. Merge on read is not free, since readers pay until compaction runs.'
- id: wl6
  depth: deep
  topic: multi-table-transactions
  prompt: 'A job writes a ledger fact table and its summary table, both log-per-table lakehouse tables, and the two must agree at every instant. The job is killed between the two commits. What does this show about the design?'
  options:
  - 'It is fine, because the failed job rolls both tables back to the previous version'
  - 'It needs compaction on both tables so that the two commits merge into one'
  - 'It needs deletion vectors on the summary table to hide the partial write'
  - 'It needs multi-table transactions, as the fact stays with no matching summary'
  answer: 'It needs multi-table transactions, as the fact stays with no matching summary'
  explanation: 'Log-per-table formats commit one table at a time, so the fact table stays committed with no summary, while a warehouse would roll both back. Rebuildable derived tables tolerate this for most pipelines, but not a ledger.'
---
