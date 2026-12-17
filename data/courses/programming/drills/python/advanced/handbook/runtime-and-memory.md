---
title: Runtime and memory
summary: How CPython runs your code and holds your data, and the tools for measuring and trimming memory.
order: 264
kind: reading
section: Python / Advanced / Handbook
source: original
---

CPython is the reference interpreter, and most of what surprises people in production comes from how it executes
code and stores objects. This page covers the runtime model first, then the memory tools you reach for when a job
grows too large.

## CPython and bytecode

Python source is compiled to bytecode, a list of small instructions for a stack-based virtual machine, and the
interpreter loop runs that list. Imported modules cache their bytecode in `__pycache__` as `.pyc` files, which saves
compile time on the next start but does not make the code itself faster. Since 3.11 the interpreter specialises hot
instructions after a few runs, so `a + b` on two floats takes a quicker path than on mixed types. Python 3.13 added
an experimental JIT that is off by default and needs a special build.

Bytecode is an implementation detail and changes between minor versions. Use `dis` to see why one form is slower
than another, not as a stable API. A common mistake is to read a disassembly from one version and assume it holds on
another.

```python
import dis

def total(prices, rate):
    return sum(p * rate for p in prices)

ops = [i.opname for i in dis.get_instructions(total)]
print(len(ops), ops[:5])
print(total.__code__.co_names, total.__code__.co_varnames)
# Output:
# 12 ['MAKE_CELL', 'RESUME', 'LOAD_GLOBAL', 'LOAD_CLOSURE', 'BUILD_TUPLE']
# ('sum',) ('prices', 'rate')
```

## Reference counting and the cycle collector

Every object carries a count of the references to it, and CPython frees the object the moment that count reaches
zero. This is why a file object closes as soon as the last name goes away, though you should not rely on it.
Reference counting cannot free a cycle, such as two nodes that point at each other, so a separate generational
collector in the `gc` module finds unreachable cycles and frees them.

`sys.getrefcount(x)` reports one more than you expect because the call itself holds a reference. Since 3.12, some
objects such as `None` and small integers are immortal and report a huge fixed count. In free-threaded builds (3.13
and later) the number may differ again, so never assert on it in a test.

The usual mistake is to put heavy work in `__del__` and expect it to run at a known time. When cycles are involved,
it runs whenever the collector next fires.

```python
import gc, sys

class Node:
    def __init__(self):
        self.peer = None

rows = ["a", "b"]
print(sys.getrefcount(rows))
alias = rows
print(sys.getrefcount(rows))
gc.disable()
a, b = Node(), Node()
a.peer, b.peer = b, a
del a, b
print(gc.collect() > 0)
# Output:
# 2
# 3
# True
```

## The global interpreter lock (GIL)

The GIL is a mutex inside CPython that lets only one thread run Python bytecode at a time. It exists because
reference counts and many internal structures are not safe to update from two threads at once. The interpreter asks
a running thread to give up the lock every few milliseconds, which you can read with `sys.getswitchinterval()`.

The effect is that threads do not speed up CPU-bound Python code, but they do help when threads spend their time
waiting on sockets, disks or C extensions that release the lock. For the full comparison see [concurrency versus
parallelism](concurrency.md#concurrency-versus-parallelism).

Python 3.13 introduced an optional free-threaded build without the GIL (PEP 703), and 3.14 lists it as officially
supported (PEP 779) but still optional. Standard builds keep the GIL. The common mistake is to assume the GIL makes
your code thread-safe. It protects the interpreter, not your logic, so `count += 1` can still lose updates.

```python
import sys

print(sys.getswitchinterval())
# True on standard builds, False on a free-threaded build that runs without the GIL
print(getattr(sys, "_is_gil_enabled", lambda: True)())
# Output:
# 0.005
# True
```

## Arrays versus lists

A list stores pointers to separate Python objects, so a list of a million floats holds a million pointers plus a
million float objects. The `array` module stores raw machine values side by side in one buffer, with a type code
such as `'d'` for 64-bit floats or `'i'` for C ints. That makes it far smaller and gives it fast sequential reads,
at the cost of holding only one numeric type.

Use an array when you hold a long column of numbers and do not want a dependency on NumPy. The mistake is to measure
a list with `sys.getsizeof` alone, which counts the pointer table and not the objects it points to, so the list
looks far smaller than it is.

The sizes below are from one 64-bit CPython 3.12 run and will differ by platform and version.

```python
import sys
from array import array

readings = [float(i) for i in range(1000)]
packed = array("d", readings)
list_only = sys.getsizeof(readings)
with_items = list_only + sum(sys.getsizeof(x) for x in readings)
print(list_only, with_items, sys.getsizeof(packed))
print(packed.itemsize, packed[10])
# Output:
# 8856 32856 8080
# 8 10.0
```

## Bytes and memoryview

Slicing a `bytes` object copies the slice, which is wasteful when you only want to look at part of a large buffer. A
`memoryview` gives a window onto the same memory without copying, and slicing a view gives another view. If the
underlying object is mutable, such as a `bytearray`, writing through the view changes the original.

This matters when you parse a binary protocol or a big file read into memory, and when you pass slices to
`struct.unpack_from` or `socket.recv_into`. The mistake is to forget that a live view keeps its source alive and
locks it: a `bytearray` with an exported view cannot be resized until the view is released.

```python
import struct

buf = bytearray(b"\x00\x00\x00\x07" + b"payload-bytes")
view = memoryview(buf)
(length,) = struct.unpack_from(">I", view, 0)
body = view[4:]
print(length, bytes(body[:7]))
body[:7] = b"PAYLOAD"
print(buf[4:11], body.obj is buf)
try:
    buf.append(1)
except BufferError as exc:
    print(exc)
# Output:
# 7 b'payload'
# bytearray(b'PAYLOAD') True
# Existing exports of data: object cannot be re-sized
```

## Measuring memory

Guessing at memory use is unreliable, so measure it. `tracemalloc` records where Python allocations happen and lets
you compare two snapshots to see which lines grew. It sees only memory allocated through Python's allocator, so it
misses most of what C extensions allocate, and it slows the program while it runs. For the whole process, read the
resident set size from the operating system, for example with `resource.getrusage` or the third-party `psutil`.

Start tracing before the code you want to examine, since earlier allocations are not recorded. The common mistake is
to compare sizes from `sys.getsizeof`, which is shallow and ignores everything an object refers to.

Here the example reports which line allocated the most, which is stable, instead of a byte count.

```python
import tracemalloc

tracemalloc.start()
before = tracemalloc.take_snapshot()
events = [{"user": i, "tags": ["a", "b"]} for i in range(10_000)]
after = tracemalloc.take_snapshot()
top = after.compare_to(before, "lineno")[0]
print(top.traceback[0].lineno, top.size_diff > 1_000_000)
print(tracemalloc.get_traced_memory()[0] > 1_000_000)
# Output:
# 5 True
# True
```

## Slots

By default each instance keeps its attributes in a per-instance dictionary. Declaring `__slots__` replaces that with
fixed storage for the named attributes, which cuts memory per instance and makes a typo in an attribute name an
error instead of a silent new attribute. It pays off when you hold millions of small objects, such as parsed
records.

Slots have costs. You cannot add attributes that are not listed, there is no `__weakref__` unless you list it, and a
subclass that does not declare its own `__slots__` gets a `__dict__` again. A frequent mistake is to add `__slots__`
to a subclass of a class that has none and expect savings. Since 3.10, `@dataclass(slots=True)` builds the slots for
you.

```python
class Plain:
    def __init__(self, sensor, value):
        self.sensor, self.value = sensor, value

class Slotted:
    __slots__ = ("sensor", "value")
    def __init__(self, sensor, value):
        self.sensor, self.value = sensor, value

p, s = Plain("t1", 2.5), Slotted("t1", 2.5)
print(hasattr(p, "__dict__"), hasattr(s, "__dict__"))
try:
    s.unit = "C"
except AttributeError as exc:
    print(exc)
# Output:
# True False
# 'Slotted' object has no attribute 'unit'
```

## Weak references

A weak reference points at an object without keeping it alive. When the last strong reference goes, the object is
freed and the weak reference reports that it is dead. `weakref.WeakValueDictionary` and `WeakKeyDictionary` build on
this, which makes them good for caches and registries that should not stop objects from being collected.

Call a `weakref.ref` to get the object, or `None` if it has gone. In CPython the entry disappears at once when the
count hits zero, but other implementations and cycles can delay it, so do not write code that depends on the exact
moment. A common mistake is to create a weak reference to a built-in such as a plain `list` or `int`, which does not
support it. Subclass it, or use a normal class.

```python
import weakref

class Model:
    def __init__(self, name):
        self.name = name

cache = weakref.WeakValueDictionary()
model = Model("churn")
cache["churn"] = model
print(list(cache), cache["churn"].name)
del model
print(list(cache))
try:
    weakref.ref([1, 2])
except TypeError as exc:
    print(exc)
# Output:
# ['churn'] churn
# []
# cannot create weak reference to 'list' object
```

## Check yourself

<details><summary>Why does `sys.getrefcount(x)` report one more than the number of names you hold?</summary>
The call passes `x` as an argument, which creates a temporary extra reference for the duration of the call.
</details>

<details><summary>What does the cycle collector free that reference counting cannot?</summary>
Groups of objects that refer to each other but are unreachable from the rest of the program, such as two nodes
pointing at each other.
</details>

<details><summary>Does the GIL make `count += 1` safe across threads?</summary>
No. It stops two threads running bytecode at the same instant, but the read, add and write are separate steps and a
switch can happen between them.
</details>

<details><summary>Which release added the optional free-threaded build, and which made it officially
supported?</summary>
3.13 added it as experimental (PEP 703). 3.14 lists it as supported (PEP 779), still as an optional build.
</details>

<details><summary>Why does `sys.getsizeof` on a list of floats understate its size?</summary>
It counts the list's own pointer table only, not the float objects the pointers refer to.
</details>

<details><summary>How does a `memoryview` avoid copying, and what does it lock?</summary>
It reads the source's buffer in place. While a view exists, an exporting `bytearray` cannot be resized.
</details>

<details><summary>What does `__slots__` remove, and when does a subclass lose the saving?</summary>
It removes the per-instance `__dict__`. A subclass that does not declare its own `__slots__` gets a `__dict__` again.
</details>
