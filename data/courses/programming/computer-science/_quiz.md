---
title: "Computer science: multiple choice"
summary: "Placement and practice questions on this module, 6 multiple choice."
questions:
- id: cs1
  depth: intro
  topic: concurrency
  prompt: "What is a race condition?"
  options:
  - "Two programs competing for the fastest run time when started on one machine"
  - "A deadlock, where every thread waits for a lock that another thread holds"
  - "A function that runs slowly because it is called repeatedly inside a tight loop"
  - "A bug where the result depends on the timing of threads using shared data"
  answer: "A bug where the result depends on the timing of threads using shared data"
  explanation: "A race condition means the outcome changes with execution timing, typically because a critical section on shared data is not protected. A deadlock is a different failure, where threads wait forever and no result is produced at all."
- id: cs2
  depth: intro
  topic: amortised-analysis
  prompt: "A dynamic array's append is described as amortised constant time. What does that claim mean?"
  options:
  - "Every single append takes constant time, however large the list has grown"
  - "Total cost over a run of appends is linear, though one append may cost O(n)"
  - "Appends are constant time on average over random inputs, assuming hashes spread out"
  - "Appends are constant time only while the list is smaller than its first allocation"
  answer: "Total cost over a run of appends is linear, though one append may cost O(n)"
  explanation: "Amortised cost is a worst-case total over a sequence, shared out across operations, with no probability involved. An occasional resize copies every element, so one append can cost O(n) while the cost per append stays constant. The average-case option describes something different."
- id: cs3
  depth: core
  topic: data-structures
  prompt: "A long-running service keeps a plain Python list named queue and removes work with queue.pop(0). Throughput collapses as the queue grows. What is the cause and the standard fix?"
  options:
  - "pop(0) triggers a garbage collection each time; call gc.disable() once in the service"
  - "pop(0) shifts every remaining item, so draining n is quadratic; use deque.popleft()"
  - "Lists are not thread-safe, so every pop needs a lock; add one around each pop call"
  - "pop(0) compares each item with the rest; keep the list sorted and use bisect"
  answer: "pop(0) shifts every remaining item, so draining n is quadratic; use deque.popleft()"
  explanation: "A list is an array, so removing the front moves everything after it, an O(n) step per pop. A deque supports appends and pops at both ends in about constant time. A lock would add cost without removing the shifting."
- id: cs4
  depth: core
  topic: algorithm-patterns
  prompt: "You need the smallest batch size at which a job fits in memory, and you can call a cheap fits(size) test on any candidate. Which pattern fits best?"
  options:
  - "Sliding window, because the answer is a contiguous stretch of sizes"
  - "Greedy choice, because you take the first size that works and never look back"
  - "Union-find, because sizes that fit can be merged into one group"
  - "Binary search on the answer, halving the range of candidate sizes"
  answer: "Binary search on the answer, halving the range of candidate sizes"
  explanation: "Searching for the smallest value that passes a test is binary search on the answer: halve the range each step and find the boundary in logarithmic time. It relies on the test being monotone, false up to some size and true from then on."
- id: cs5
  depth: deep
  topic: race-conditions-gil
  prompt: "Four threads each run `box['n'] += 1` 500,000 times on a shared dict, on a standard CPython build with the GIL. Three test runs all return exactly 2,000,000, so the team ships it without a lock. What is the flaw in that reasoning?"
  options:
  - "The result is correct by design, since the GIL makes += on a dict item atomic"
  - "Threads never preempt one another in CPython, so a lock would only slow the code down for no gain"
  - "The only risk is integer overflow past two million, so a float counter is needed instead"
  - "+= is load, add, store, so a switch between them loses an update; three passes prove nothing"
  answer: "+= is load, add, store, so a switch between them loses an update; three passes prove nothing"
  explanation: "The GIL gives one thread at a time, not atomic multi-step updates, and a switch between the load and the store loses an update. Passing runs show the race did not fire, not that it cannot, and a free-threaded build loses many updates on the same code. Add the lock."
- id: cs6
  depth: deep
  topic: dict-internals
  prompt: "A service uses a dict as a work table holding a million entries. After a burst it deletes all but ten keys. Memory stays high, and looping over those ten keys is far slower than looping over a fresh dict of the same ten. What is going on, and what is the cheap fix?"
  options:
  - "The garbage collector has not yet run; call gc.collect() after the deletes to shrink the table"
  - "Deleted keys leave hash collisions that slow every probe; switch to a wider hash function now"
  - "Deletes leave holes that only an insert-time resize clears, so iteration walks them; dict(d) rebuilds it"
  - "Python keeps deleted values alive until the interpreter exits; restart the whole process to free them again"
  answer: "Deletes leave holes that only an insert-time resize clears, so iteration walks them; dict(d) rebuilds it"
  explanation: "A deleted slot cannot simply be marked empty because other keys' probe sequences may pass through it, so a placeholder remains, and the entries array keeps its hole. Nothing shrinks the table on delete, so iteration still walks the million slots. Forcing a collection frees no more, since the memory belongs to the dict itself."
---
