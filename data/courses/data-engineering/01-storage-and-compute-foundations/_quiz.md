---
title: 'Storage and compute foundations: multiple choice'
summary: Placement and practice questions on this module, 6 multiple choice.
questions:
- id: st1
  depth: intro
  topic: oltp-vs-olap
  prompt: 'Which description fits an analytical (OLAP) workload rather than a transactional (OLTP) one?'
  options:
  - 'A few rows found by key, with random low-latency writes and a need for the latest state'
  - 'Aggregates over many rows of history, bulk-loaded or streamed, used by analysts'
  - 'Frequent single-row updates from many application users, each needing an instant reply'
  - 'Point lookups on a primary key that return one customer record within milliseconds'
  answer: 'Aggregates over many rows of history, bulk-loaded or streamed, used by analysts'
  explanation: 'OLAP work scans and aggregates a large amount of history for analysts. The first option is the OLTP pattern, where a few rows are found by key and the latest state matters.'
- id: st2
  depth: intro
  topic: timeouts
  prompt: 'A client sends a write to a remote service and the request times out. What does the timeout tell you?'
  options:
  - 'The request was lost on the network, so it is safe to send it again unchanged'
  - 'The server has crashed, so the write was certainly not applied'
  - 'The write was applied and only the reply was slow, so a longer wait will confirm it'
  - 'Nothing certain about the outcome: it may or may not have been applied'
  answer: 'Nothing certain about the outcome: it may or may not have been applied'
  explanation: 'A timeout means the outcome is unknown. The request may have been lost, the server may be dead, or the work may be done with the reply lost, so reading it as a failure is the pitfall.'
- id: st3
  depth: core
  topic: index-selectivity
  prompt: 'A dashboard filters a table of 1M trips in a column store on pickup_zone, and the busiest zone holds about one row in six. Someone proposes adding an index on pickup_zone. What is the better first move?'
  options:
  - 'Sort or cluster on pickup_zone and let block statistics skip data'
  - 'Add the index, since an index always beats a scan on a filtered column'
  - 'Add an index on every column that the dashboard filters or groups by'
  - 'Copy the table into a row store so that the index can be used'
  answer: 'Sort or cluster on pickup_zone and let block statistics skip data'
  explanation: 'An index on a low-selectivity column, where a filter matches about a sixth of the rows, can be slower than the scan it replaces. Clustering on the filter column lets the engine skip blocks, whereas the first wrong option assumes an index always wins.'
- id: st4
  depth: core
  topic: retries-and-request-ids
  prompt: 'A payment client retries a charge request after a timeout, and in testing some customers are charged twice. What is the standard fix?'
  options:
  - 'Lengthen the timeout until the reply always arrives, so retries are never needed'
  - 'Cap retries at one, because duplicates only appear from the second retry on'
  - 'Send a request ID with each charge so the receiver can ignore repeats'
  - 'Treat every timeout as a failure and report the charge as not made'
  answer: 'Send a request ID with each charge so the receiver can ignore repeats'
  explanation: 'At-least-once delivery is made harmless by deduplicating on the receiving side, using a request ID or natural key. A single retry can still duplicate a write that had already been applied.'
- id: st5
  depth: deep
  topic: fencing-tokens
  prompt: 'A client holds a lock lease, pauses (for example in garbage collection) until the lease expires, and a second client takes the lock. The first client then wakes and writes to shared storage. Which defence works?'
  options:
  - 'Have the client check that its lease is still valid just before each write'
  - 'Increasing tokens, with storage rejecting any token lower than one already seen'
  - 'Give the lease a longer duration than any pause the client has ever had'
  - 'Have the client compare its own wall clock with the lock service clock before writing'
  answer: 'Increasing tokens, with storage rejecting any token lower than one already seen'
  explanation: 'The check has to live in the resource, because a paused client can pass its own lease check and then act after a pause. A longer lease only makes the failure rarer, not impossible.'
- id: st6
  depth: deep
  topic: lsm-tree-reads
  prompt: 'In a log-structured merge tree, a lookup for a key that does not exist is slower than a lookup for a recently written key. Why, and what is the usual remedy?'
  options:
  - 'The in-memory table must be flushed first, so keep it smaller to flush sooner'
  - 'Reads must lock every segment before answering, so spread the tree over more nodes'
  - 'Deleted keys leave markers that must be read, so compact more often'
  - 'Proving absence means searching every segment; a Bloom filter skips most'
  answer: 'Proving absence means searching every segment; a Bloom filter skips most'
  explanation: 'A key that was never written can only be ruled out by opening every segment, which a Bloom filter per segment mostly avoids. More frequent compaction cuts the segment count but does not remove the cost.'
---
