---
title: Concurrency
summary: Threads, processes and asyncio in CPython, what each is for, and how to choose between them.
order: 265
kind: reading
section: Python / Advanced / Handbook
source: original
---

Concurrent code in Python is mostly a question of where your program waits and what it waits for. This page goes
from the vocabulary through each tool in the standard library to a rule for choosing one.

## Concurrency versus parallelism

Concurrency means several tasks are in progress during the same period, so that one can run while another waits.
Parallelism means two pieces of work execute at the same instant on different cores. You can have the first without
the second: one thread can juggle a thousand open connections by switching whenever one is waiting for data.

The distinction decides your tool. If the work is waiting, such as network calls, disk reads or database queries,
concurrency is enough and you pay for no extra cores. If the work is computing, such as parsing, feature building or
compression, you need parallelism, which in standard CPython means separate processes because of the GIL.

The mistake is to reach for threads to speed up a calculation and see no gain, or to reach for processes for a job
that only waits and pay for process start-up and data copying. First find out which kind of wait you have.

```python
import asyncio
import time

async def fetch(name, delay):
    await asyncio.sleep(delay)
    return name

async def main():
    start = time.perf_counter()
    names = await asyncio.gather(fetch("orders", 0.3), fetch("users", 0.3), fetch("events", 0.3))
    print(names, time.perf_counter() - start < 0.6)

asyncio.run(main())
# Output:
# ['orders', 'users', 'events'] True
```

## Threads

A thread is an independent flow of execution inside one process, sharing the same memory. In CPython, threads run
Python bytecode one at a time, but a thread blocked on I/O releases the lock, so many threads waiting on the network
make progress together. That makes `ThreadPoolExecutor` the simplest way to run a few dozen blocking calls at once.

Submit work with `submit`, which returns a future, or with `map`, which yields results in input order. An exception
raised in a worker is stored and raised again when you call `result()`, so a failed call is invisible until you ask
for its result. Forgetting to collect results is the common mistake, and it silently swallows errors.

Threads share state, so every mutable structure they touch needs care. Keep workers pure where you can and return
values instead of appending to a shared list.

```python
import time
from concurrent.futures import ThreadPoolExecutor

def fetch_status(url):
    time.sleep(0.2)
    if "bad" in url:
        raise ValueError(f"unreachable {url}")
    return url.rsplit("/", 1)[-1], 200

urls = ["https://api.test/a", "https://api.test/bad", "https://api.test/c"]
with ThreadPoolExecutor(max_workers=3) as pool:
    futures = [pool.submit(fetch_status, u) for u in urls]
for f in futures:
    try:
        print(f.result())
    except ValueError as exc:
        print("failed:", exc)
# Output:
# ('a', 200)
# failed: unreachable https://api.test/bad
# ('c', 200)
```

## Processes

Each process has its own interpreter, its own GIL and its own memory, so processes run Python code truly in
parallel. Use `ProcessPoolExecutor` or `multiprocessing.Pool` for CPU-bound work that splits into independent
chunks. The price is start-up time and the cost of pickling arguments and results across the process boundary.

How a child process starts matters. With `spawn` the child imports your main module afresh, so top-level code must
sit under `if __name__ == "__main__":` or it runs again in every child. macOS and Windows use `spawn`. Linux used
`fork` until Python 3.14, which changed the POSIX default to `forkserver` (macOS and Windows are unchanged). Python
3.12 already warns when you fork a process that has threads. Name the method explicitly with
`multiprocessing.get_context("spawn")` if your code must behave the same everywhere.

Python 3.14 also adds `InterpreterPoolExecutor`, which runs work in subinterpreters inside one process.

```python
import os
from concurrent.futures import ProcessPoolExecutor

def checksum(chunk):
    return sum(i * i for i in chunk), os.getpid()

if __name__ == "__main__":
    chunks = [range(0, 1000), range(1000, 2000), range(2000, 3000)]
    with ProcessPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(checksum, chunks))
    print([total for total, _ in results])
    print(all(pid != os.getpid() for _, pid in results))
# Output:
# [332833500, 2331833500, 6330833500]
# True
```

## Passing data between processes

Processes do not share ordinary objects, so data crosses the boundary by being copied. A `multiprocessing.Queue`
carries pickled objects between any number of producers and consumers. A `Pipe` joins exactly two ends and is faster
for one-to-one traffic. For large arrays, `multiprocessing.shared_memory` lets several processes map the same block
of bytes, which avoids the copy but leaves synchronisation to you.

Everything you send must be picklable, so lambdas, open files and database connections cannot go through. Pickling a
big object for each small task can cost more than the task itself, so send batches or paths rather than rows.

The classic deadlock is calling `join()` on a child before draining the queue it writes to. The child cannot exit
while its output is still buffered, and you are waiting for it to exit. Read the results first, then join. A
sentinel such as `None` tells the consumer when to stop.

```python
import multiprocessing as mp

def worker(inbox, outbox):
    for batch in iter(inbox.get, None):
        outbox.put({"rows": len(batch), "total": sum(batch)})
    outbox.put(None)

if __name__ == "__main__":
    inbox, outbox = mp.Queue(), mp.Queue()
    proc = mp.Process(target=worker, args=(inbox, outbox))
    proc.start()
    for batch in ([1, 2, 3], [10, 20]):
        inbox.put(batch)
    inbox.put(None)
    for result in iter(outbox.get, None):
        print(result)
    proc.join()
# Output:
# {'rows': 3, 'total': 6}
# {'rows': 2, 'total': 30}
```

## Race conditions and locks

A race condition is a bug whose result depends on how operations from different threads interleave. The typical
shape is check then act: one thread checks a condition, another changes it, and the first acts on stale information.
Even `count += 1` is a read, an add and a write, so two threads can both read the same value and lose an update.

A `threading.Lock` makes a block of code run by one thread at a time, and the `with lock:` form releases it even on
an exception. Keep the locked region small, but make sure it covers the whole check and the whole act. Locking only
the write fixes nothing.

Races are hard to reproduce, since they depend on timing. The mistake is to conclude that code is safe because a
test passed a thousand times. The example forces the bad interleaving with a short sleep so that you can see it
every time. Prefer queues and immutable data over shared state, and when two locks are needed, always take them in
the same order to avoid deadlock.

```python
import threading
import time
from contextlib import nullcontext

def run(guard):
    balance = [100]
    def withdraw(amount):
        with guard:
            if balance[0] >= amount:
                time.sleep(0.01)
                balance[0] -= amount
    threads = [threading.Thread(target=withdraw, args=(80,)) for _ in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return balance[0]

print(run(nullcontext()))
print(run(threading.Lock()))
# Output:
# -60
# 20
```

## asyncio

`asyncio` runs many tasks on one thread with an event loop. A task runs until it reaches an `await` on something
that is not ready, and then the loop runs another task. Because switches happen only at `await`, you need few locks,
and thousands of connections cost little memory compared with thousands of threads.

Since 3.11, `asyncio.TaskGroup` is the clearest way to run tasks together: it waits for all of them and cancels the
rest if one fails. `asyncio.timeout()` bounds a block of awaits, and a `Semaphore` caps how many tasks hit a service
at once.

The big mistake is calling blocking code inside a coroutine, such as `time.sleep`, `requests.get` or a heavy loop.
It stops the whole loop, and every other task freezes with it. Wrap unavoidable blocking calls in
`asyncio.to_thread`, or use an async client library.

```python
import asyncio

async def score(doc_id, gate):
    async with gate:
        await asyncio.sleep(0.05)
        return doc_id, doc_id * 2

async def main():
    gate = asyncio.Semaphore(2)
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(score(i, gate)) for i in range(5)]
    print([t.result() for t in tasks])
    try:
        async with asyncio.timeout(0.01):
            await asyncio.sleep(1)
    except TimeoutError:
        print("timed out")

asyncio.run(main())
# Output:
# [(0, 0), (1, 2), (2, 4), (3, 6), (4, 8)]
# timed out
```

## Choosing a model

Start from where the time goes. If the job waits on many network or disk calls, use threads for a modest number of
calls with ordinary blocking libraries, or `asyncio` when you have thousands of connections and async libraries are
available. If the job computes on Python objects, use processes. If the heavy work sits in a C extension that
releases the GIL, such as NumPy on large arrays or compression, threads can run in parallel after all.

Measure before choosing, and measure with your real data sizes, since process pools lose their edge when chunks are
small. The `concurrent.futures` executors share one interface, so you can write the code once and swap the pool
class after profiling.

The common mistake is mixing the models carelessly: starting a process pool from inside a running event loop without
`run_in_executor`, or forking a process that already has threads. Free-threaded builds from 3.13 may change this
advice for CPU-bound threads once your libraries support them.

```python
import re
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

def count_errors(text):
    return len(re.findall(r"ERROR", text))

def run(executor_cls, items):
    with executor_cls(max_workers=2) as pool:
        return list(pool.map(count_errors, items))

if __name__ == "__main__":
    logs = ["ERROR a ERROR b", "ok", "ERROR c"]
    print(run(ThreadPoolExecutor, logs))
    print(run(ProcessPoolExecutor, logs))
# Output:
# [2, 0, 1]
# [2, 0, 1]
```

## Check yourself

<details><summary>Give a workload that needs concurrency but not parallelism.</summary>
Many HTTP calls that mostly wait for responses. One thread or event loop can overlap the waits.
</details>

<details><summary>Why do threads not speed up a CPU-bound Python loop on a standard build?</summary>
The GIL lets only one thread run bytecode at a time, so the threads take turns on one core.
</details>

<details><summary>Why must process-pool code sit under `if __name__ == "__main__":`?</summary>
With the `spawn` start method each child imports the main module again. Without the guard the pool would be created
in every child.
</details>

<details><summary>What changed about the default start method in Python 3.14?</summary>
On POSIX systems other than macOS the default moved from `fork` to `forkserver`. macOS and Windows already used `spawn`.
</details>

<details><summary>Why can calling `join()` before reading a child's queue hang?</summary>
The child cannot exit until its buffered output is consumed, while the parent waits for the child to exit.
</details>

<details><summary>What does a lock around only the write fix in a check-then-act race?</summary>
Nothing. The check and the act must be inside the same locked region.
</details>

<details><summary>What does a blocking call inside a coroutine do?</summary>
It blocks the event loop, so every other task stops until the call returns. Use `asyncio.to_thread` or an async library.
</details>
