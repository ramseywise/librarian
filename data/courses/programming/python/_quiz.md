---
title: "Python: multiple choice"
summary: "Placement and practice questions on this module, 6 multiple choice."
questions:
- id: py1
  depth: intro
  topic: functions
  prompt: "A function body has no return statement. What does the call `x = f()` leave in x?"
  options:
  - "0"
  - "None"
  - "False"
  - "The value of the last expression in the body"
  answer: "None"
  explanation: "A Python function that finishes without a return gives back None. The last-expression rule belongs to some other languages, not Python, which is why `x = print(...)` leaves x as None."
- id: py2
  depth: intro
  topic: generators
  prompt: "What is the main benefit of writing a function with `yield` instead of one that builds and returns a full list?"
  options:
  - "It runs the body in a separate thread so the caller never has to wait for any result"
  - "It caches every result it yields, so a second loop over it is much faster"
  - "It can be looped over any number of times, restarting from the first item"
  - "It produces values one at a time on request, so huge inputs fit in constant memory"
  answer: "It produces values one at a time on request, so huge inputs fit in constant memory"
  explanation: "A generator pauses at each yield and holds only the current item, which suits a huge log file. It is single-use and does not cache or use threads, so a second loop over an exhausted generator yields nothing."
- id: py3
  depth: core
  topic: mutable-default-argument
  prompt: |-
    What does this print?

        def add(item, bucket=[]):
            bucket.append(item)
            return bucket

        a = add(1)
        b = add(2)
        print(a is b, b)
  options:
  - "True [1, 2]"
  - "False [2]"
  - "False [1, 2]"
  - "True [2]"
  answer: "True [1, 2]"
  explanation: "The default list is created once, when the def runs, and is shared by every call that omits the argument. Both calls return that same object, so `a is b` is True and it holds both items. The fix is a None default and a fresh list inside the function."
- id: py4
  depth: core
  topic: concurrency
  prompt: "A pure-Python function spends 30 seconds of CPU per file parsing and scoring text. You have eight files and eight idle cores on a standard CPython build. Which tool gives a real speed-up?"
  options:
  - "ThreadPoolExecutor, because threads run Python code in parallel on separate cores"
  - "asyncio with a TaskGroup, because tasks overlap their waiting on the CPU work"
  - "ProcessPoolExecutor, because each worker has its own interpreter and GIL"
  - "A Semaphore around the work, because it stops the cores being overloaded"
  answer: "ProcessPoolExecutor, because each worker has its own interpreter and GIL"
  explanation: "CPU-bound pure Python needs separate processes, since the GIL lets only one thread run bytecode at a time. Threads and asyncio help only when the work is mostly waiting on I/O, and a semaphore limits concurrency without adding any."
- id: py5
  depth: core
  topic: mro-super
  prompt: |-
    What does this return, and why?

        class Base:
            def go(self): return ["Base"]

        class X(Base):
            def go(self): return ["X"] + super().go()

        class Y(Base):
            def go(self): return ["Y"] + super().go()

        class Z(X, Y): pass

        Z().go()
  options:
  - "['X', 'Base'], because super() in X calls X's own parent, Base"
  - "['X', 'Y', 'Base'], because super() follows the MRO of Z, where Y follows X"
  - "['X', 'Base', 'Y'], because super() runs the parent first and then the sibling"
  - "['Z', 'X', 'Y', 'Base'], because super() also runs a method defined on Z"
  answer: "['X', 'Y', 'Base'], because super() follows the MRO of Z, where Y follows X"
  explanation: "super() does not mean the parent. It searches the MRO of the instance's class (Z, X, Y, Base, object) from the entry after the class where the call is written, so X reaches Y, which X never mentions. The first option is what X().go() alone would give."
- id: py6
  depth: deep
  topic: garbage-collection
  prompt: "A long-running service loads several million small dicts and lists at start-up and keeps them for its whole life. Afterwards, request latency shows occasional pauses that grow as the dataset grows, and profiles put them in the cyclic garbage collector. Which explanation and mitigation fit?"
  options:
  - "Reference counting frees objects in bursts at zero, so gc.disable() is harmless because refcounts free every object anyway"
  - "Freed memory is not returned to the operating system, so calling gc.collect() at the start of every request removes the pauses"
  - "The collector holds the GIL on a thread of its own, so moving request handling to a ThreadPoolExecutor removes the long pauses"
  - "Full collections visit every tracked container, so pauses grow with the heap, and gc.freeze() after loading removes that cost"
  answer: "Full collections visit every tracked container, so pauses grow with the heap, and gc.freeze() after loading removes that cost"
  explanation: "The cycle collector touches every tracked object in a full collection, so a large long-lived heap means long pauses. gc.freeze() moves existing objects to a permanent generation it ignores. Disabling the collector outright is a trap, since reference counting cannot free cycles."
---
