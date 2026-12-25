---
title: "SQL: multiple choice"
summary: "Placement and practice questions on this module, 6 multiple choice."
questions:
- id: sq1
  depth: intro
  topic: nulls
  prompt: "In SQL, what does the expression `NULL = NULL` evaluate to?"
  options:
  - "true, because both sides hold exactly the same value"
  - "false, because NULL is not equal to anything at all"
  - "an error, because NULL values cannot be compared"
  - "NULL (unknown), so WHERE would not keep the row"
  answer: "NULL (unknown), so WHERE would not keep the row"
  explanation: "NULL means unknown, and any comparison with an unknown is itself unknown. WHERE keeps only rows where the condition is true, so unknown behaves like false there but is not the same value. That is why you write IS NULL instead."
- id: sq2
  depth: intro
  topic: window-functions
  prompt: "What distinguishes a window function from an ordinary aggregate such as SUM with GROUP BY?"
  options:
  - "It always sorts the result rows, so it can replace ORDER BY in a query"
  - "It computes over a group of rows but keeps every row in the result"
  - "It can only be applied to numeric columns, never to text or dates"
  - "It runs before WHERE, so it sees the whole unfiltered table"
  answer: "It computes over a group of rows but keeps every row in the result"
  explanation: "An aggregate collapses each group to one row, whereas a window function attaches the group-level value to each row. Window functions actually run after WHERE, GROUP BY and HAVING, so the last option has it backwards."
- id: sq3
  depth: core
  topic: left-join
  prompt: |-
    You want every facility with its September booking count, showing 0 where there are none. You write:

        SELECT f.name, count(b.bookid) AS n
        FROM facilities f
        LEFT JOIN bookings b ON b.facid = f.facid
        WHERE b.starttime >= '2012-09-01' AND b.starttime < '2012-10-01'
        GROUP BY f.name;

    Facilities with no September bookings are missing from the result. Why, and what is the fix?
  options:
  - "count(b.bookid) ignores NULLs, so switch to count(*) to keep the zero rows"
  - "LEFT JOIN drops unmatched rows unless a RIGHT JOIN is also in the query"
  - "GROUP BY removes zero-count groups, so add HAVING n >= 0 to bring them back"
  - "WHERE discards the NULL rows the join kept, so move the date test into ON"
  answer: "WHERE discards the NULL rows the join kept, so move the date test into ON"
  explanation: "For an unmatched facility every b column is NULL, and the date test on NULL is not true, so WHERE removes the row and the LEFT JOIN behaves like an inner join. Switching to count(*) would be wrong as well, since an unmatched facility would count as 1."
- id: sq4
  depth: core
  topic: indexes
  prompt: "In PostgreSQL, a table has one plain B-tree composite index on (memid, starttime), and memid has many distinct values. Which query can use it for an efficient search?"
  options:
  - "WHERE starttime >= '2012-09-01', with no condition on memid"
  - "WHERE date(starttime) = '2012-09-14', a function over the column"
  - "WHERE memid = 5 AND starttime >= '2012-09-01'"
  - "WHERE surname LIKE '%mith', a leading wildcard on another column"
  answer: "WHERE memid = 5 AND starttime >= '2012-09-01'"
  explanation: "The index is sorted by memid and then by starttime within each memid, so an equality on the leading column followed by a range on the next is the ideal shape. A filter on starttime alone lacks the leading column, and wrapping a column in date() hides it from the index."
- id: sq5
  depth: core
  topic: window-frames
  prompt: |-
    Table s has rows (d, v): (1, 10), (2, 5), (2, 5), (3, 1). Using the default frame (no frame clause), what running totals does this give for the two rows where d = 2?

        SELECT d, v, sum(v) OVER (ORDER BY d) AS running FROM s;
  options:
  - "15 and 20"
  - "10 and 15"
  - "5 and 10"
  - "20 and 20"
  answer: "20 and 20"
  explanation: "With an ORDER BY and no frame, the default frame is RANGE from the start to the current row, which includes all peers: rows with an equal sort key. Both d = 2 rows therefore see 10 + 5 + 5 = 20. Writing ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW gives the 15 and 20 many people expect."
- id: sq6
  depth: deep
  topic: index-selectivity
  prompt: "An orders table has an index on status. A query filtering status = 'shipped' still shows a full table scan in its plan, and statistics are up to date. About 70 per cent of the rows are 'shipped'. What is the most likely explanation?"
  options:
  - "The planner is right: most rows match, so many random lookups cost more than one scan"
  - "The planner is wrong: an index hint should be forced on every query that filters on status"
  - "B-tree indexes cannot serve equality tests on text columns, so status needs a hash index"
  - "Indexes only help ORDER BY and never WHERE, so the planner skips it for a filter"
  answer: "The planner is right: most rows match, so many random lookups cost more than one scan"
  explanation: "An index pays off when the predicate is selective. With low selectivity the lookups plus row fetches exceed a straight scan. Forcing the index would likely make the query slower, and every extra index also adds write cost to inserts, updates and deletes."
---
