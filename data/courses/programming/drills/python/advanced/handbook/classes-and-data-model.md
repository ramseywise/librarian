---
title: Classes and the data model
summary: How Python classes hook into the language through special methods, descriptors and class creation.
order: 266
kind: reading
section: Python / Advanced / Handbook
source: original
---

Python's data model is the set of hooks that lets your own classes behave like built-in types. Interview questions
about classes are usually questions about which hook runs when, and why.

## Special methods

Special methods, also called dunder methods, are the names Python looks up when you use syntax. `len(x)` calls
`type(x).__len__`, `x[i]` calls `__getitem__`, `a + b` calls `__add__`, and `print(x)` falls back to `__repr__` if
there is no `__str__`. Python finds them on the class, not on the instance, so assigning `obj.__len__ = ...` does
nothing.

Implementing a few methods gives you much more. A class with `__len__` and `__getitem__` can be iterated, reversed,
searched with `in` and passed to `max`, because the interpreter falls back to indexing from zero. Always write a
`__repr__` that helps debugging.

A common mistake involves equality. Defining `__eq__` without `__hash__` makes the class unhashable, because Python
sets `__hash__` to `None`. Equal objects must hash equally, so define both or use a frozen dataclass.

```python
class Window:
    def __init__(self, values):
        self._values = list(values)
    def __len__(self):
        return len(self._values)
    def __getitem__(self, i):
        return self._values[i]
    def __add__(self, other):
        return Window(self._values + other._values)
    def __repr__(self):
        return f"Window({self._values!r})"

w = Window([3, 5, 8]) + Window([13])
print(w, len(w), w[1:3])
print(8 in w, list(reversed(w)), max(w))
# Output:
# Window([3, 5, 8, 13]) 4 [5, 8]
# True [13, 8, 5, 3] 13
```

## Encapsulation and properties

Python has no private keyword. A leading underscore tells readers that an attribute is internal, and a double
leading underscore triggers name mangling, which rewrites `__x` to `_ClassName__x` to avoid clashes in subclasses.
It is a guard against accidents, not a security feature.

Start with a plain public attribute. If you later need validation or a computed value, turn it into a `property` and
callers do not change. The getter runs on read, the setter runs on assignment, and a property with no setter is
read-only. This is why Python code rarely has `get_x` and `set_x` methods.

The mistake is to do slow or surprising work in a property. Callers expect attribute access to be cheap, so a
property that queries a database on every read will cause trouble. Use `functools.cached_property` for a value
computed once, or an ordinary method when the work is visible.

```python
class Threshold:
    def __init__(self, value):
        self.value = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, v):
        if not 0 <= v <= 1:
            raise ValueError(f"threshold must be in [0, 1], got {v}")
        self._value = v

t = Threshold(0.8)
t.value = 0.9
print(t.value, t.__dict__)
try:
    t.value = 1.5
except ValueError as exc:
    print(exc)
# Output:
# 0.9 {'_value': 0.9}
# threshold must be in [0, 1], got 1.5
```

## Inheritance and composition

Inheritance models "is a": a `CsvReader` is a `Reader`, and code written for `Reader` should accept it. Composition
models "has a": a `Pipeline` has a list of steps. Inheritance couples the child to the parent's internals, so use it
for real substitutability and prefer composition to reuse code.

Subclassing built-in containers shows the risk. The C implementation of `dict.update` does not call your overridden
`__setitem__`, so the rule you added is bypassed. The same happens with `list.extend` and `append`. Either subclass
`collections.UserDict`, which routes everything through the Python-level methods, or wrap a dict in your own class
and expose only the operations you want.

A good test is to ask whether you would be happy for every method of the parent to appear on the child. If not, hold
the parent as an attribute instead.

```python
class LowerKeys(dict):
    def __setitem__(self, key, value):
        super().__setitem__(key.lower(), value)

class Headers:
    def __init__(self):
        self._data = {}
    def __setitem__(self, key, value):
        self._data[key.lower()] = value
    def update(self, **items):
        for key, value in items.items():
            self[key] = value

d = LowerKeys()
d["Region"] = 1
d.update(Country=2)
print(dict(d))
h = Headers()
h.update(Country=2)
print(h._data)
# Output:
# {'region': 1, 'Country': 2}
# {'country': 2}
```

## Method resolution order (MRO)

With multiple inheritance, Python must decide which parent's method wins. It builds a linear order of classes, the
MRO, using the C3 algorithm. A class always comes before its parents, and the order in which you list the bases is
kept. Read it from `Class.__mro__`. If no consistent order exists, defining the class raises `TypeError`.

`super()` does not mean "the parent". It means "the next class after this one in the MRO of the instance". That is
what makes cooperative multiple inheritance work: each method calls `super()` and the chain visits every class once,
including a shared base in a diamond.

The mistake is to call a parent directly, as in `Base.load(self)`, in a hierarchy with mixins. That skips classes in
between and can run the shared base twice. If one class in the chain does not call `super()`, the classes after it
never run.

```python
class Base:
    def load(self):
        return ["base"]

class Cleaned(Base):
    def load(self):
        return ["clean"] + super().load()

class Logged(Base):
    def load(self):
        return ["log"] + super().load()

class Job(Cleaned, Logged):
    def load(self):
        return ["job"] + super().load()

print([c.__name__ for c in Job.__mro__])
print(Job().load())
# Output:
# ['Job', 'Cleaned', 'Logged', 'Base', 'object']
# ['job', 'clean', 'log', 'base']
```

## Abstract base classes and protocols

An abstract base class, from the `abc` module, declares methods that subclasses must implement. Trying to
instantiate a class that still has abstract methods raises `TypeError`, so a missing method is caught when the
object is built rather than deep in a run. This is nominal typing: a class counts only if it inherits.

A `typing.Protocol` is structural typing, often called static duck typing. Any class with the right methods
satisfies it, with no inheritance. Type checkers use it, which lets you describe what a function needs, such as
"something with a `read` method", without forcing callers to import your base class.

Add `@runtime_checkable` to use a protocol with `isinstance`, but know that it only checks that the names exist, not
their signatures. The common mistake is to expect it to validate arguments or return types. Choose an ABC when you
share code through inheritance and need a hard error, and a protocol when you want to accept anything shaped right.

```python
from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable

class Store(ABC):
    @abstractmethod
    def save(self, key, value): ...

@runtime_checkable
class Reader(Protocol):
    def read(self, key): ...

class MemoryStore:
    def read(self, key):
        return {"a": 1}.get(key)

try:
    Store()
except TypeError as exc:
    print(exc)
print(isinstance(MemoryStore(), Reader), isinstance(MemoryStore(), Store))
# Output:
# Can't instantiate abstract class Store without an implementation for abstract method 'save'
# True False
```

## Class methods and static methods

A regular method receives the instance. A `classmethod` receives the class instead, and a `staticmethod` receives
nothing special and is just a function stored in the class namespace for organisation.

The main use of `classmethod` is an alternative constructor, such as `from_csv` or `from_env`. Because it gets
`cls`, calling it on a subclass builds the subclass, which a hard-coded class name would break. It is also how you
reach class-level state.

Use `staticmethod` sparingly. If a function does not touch the class or instance, a plain module-level function is
often clearer, and it is easier to test and import. The usual mistake is to write a `classmethod` that ignores `cls`
and calls `Reading(...)` by name, which makes every subclass return the base type.

```python
class Reading:
    def __init__(self, sensor, value):
        self.sensor, self.value = sensor, value

    @classmethod
    def from_csv(cls, line):
        sensor, raw = line.strip().split(",")
        return cls(sensor, float(raw))

    @staticmethod
    def is_valid(line):
        return line.count(",") == 1

    def __repr__(self):
        return f"{type(self).__name__}({self.sensor!r}, {self.value})"

class CalibratedReading(Reading):
    pass

print(Reading.from_csv("t1,20.5"))
print(CalibratedReading.from_csv("t2,19.0"), Reading.is_valid("bad"))
# Output:
# Reading('t1', 20.5)
# CalibratedReading('t2', 19.0) False
```

## Descriptors

A descriptor is an object stored on a class that defines `__get__`, and optionally `__set__` or `__delete__`. When
you access an attribute, Python checks the class for a descriptor and calls its methods. Functions, `property`,
`classmethod`, `staticmethod` and slots are all descriptors, which is how a function becomes a bound method.

The lookup order matters. A data descriptor, one with `__set__` or `__delete__`, wins over the instance `__dict__`.
A non-data descriptor, such as a plain function, loses to an instance attribute of the same name. Define
`__set_name__` to learn the attribute name the class gave you, so one descriptor class can serve many fields.

Descriptors are the right tool when the same validation applies to several attributes, where repeating a property
for each would be noisy. The mistake is to store the value on the descriptor itself, which is shared by every
instance. Store it on the instance, as below, or in a weak-keyed mapping.

```python
class Positive:
    def __set_name__(self, owner, name):
        self.name = "_" + name
    def __get__(self, obj, owner=None):
        return self if obj is None else getattr(obj, self.name)
    def __set__(self, obj, value):
        if value <= 0:
            raise ValueError(f"{self.name[1:]} must be positive")
        setattr(obj, self.name, value)

class Batch:
    size = Positive()
    rate = Positive()

b = Batch()
b.size = 32
print(b.size, vars(b))
try:
    b.rate = -1
except ValueError as exc:
    print(exc)
# Output:
# 32 {'_size': 32}
# rate must be positive
```

## Class creation hooks and metaclasses

A class statement runs its body and then calls its metaclass, `type` by default, to build the class object. You can
hook into that. `__init_subclass__` runs on the parent whenever a subclass is defined, which covers most needs such
as registering plugins or checking that a subclass sets required attributes. It accepts keyword arguments from the
class statement.

A metaclass is the class of a class. Write one only when you must change how the class itself is built, for example
to alter the namespace with `__prepare__` or to control `__call__` on the class. They are inherited, they conflict
when two bases use different metaclasses, and they are hard to debug.

Try `__init_subclass__` first, then a class decorator, and only then a metaclass. A frequent mistake is to forget to
call `super().__init_subclass__(**kwargs)`, which breaks cooperating parents.

```python
class Exporter:
    registry = {}

    def __init_subclass__(cls, fmt=None, **kwargs):
        super().__init_subclass__(**kwargs)
        if fmt:
            Exporter.registry[fmt] = cls

class CsvExporter(Exporter, fmt="csv"):
    pass

class JsonExporter(Exporter, fmt="json"):
    pass

print(sorted(Exporter.registry), Exporter.registry["csv"].__name__)
Model = type("Model", (), {"table": "events"})
print(Model.table, type(Model), type(Exporter) is type)
# Output:
# ['csv', 'json'] CsvExporter
# events <class 'type'> True
```

## Callable objects

Anything with a `__call__` method can be called like a function. Functions, bound methods, classes and
`functools.partial` objects are all callable, and `callable(x)` tests for it. Calling a class runs its metaclass's
`__call__`, which creates an instance.

A callable object is a function that carries state and configuration. It suits a fitted transformation, a scorer
with loaded parameters, or a client with a connection, where the setup is done once and the call is cheap. You can
pass it anywhere a function is expected, such as `map`, `sorted(key=...)` or a callback.

Compare it with a closure, which also holds state. A class is easier to inspect and test and can offer extra
methods. A closure is shorter when there is only one function. The usual mistake is to forget that instances are
callable too, so `callable(Scaler)` and `callable(scale)` are both true, which matters when code treats "callable"
as "a plain function".

```python
class Scaler:
    def __init__(self, values):
        self.lo, self.hi = min(values), max(values)

    def __call__(self, x):
        return (x - self.lo) / (self.hi - self.lo)

scale = Scaler([10, 20, 30])
print(list(map(scale, [10, 15, 30])))
print(callable(scale), callable(Scaler), callable(print), callable("text"))
# Output:
# [0.0, 0.25, 1.0]
# True True True False
```

## Check yourself

<details><summary>Why does assigning `obj.__len__ = lambda: 3` not change `len(obj)`?</summary>
Python looks special methods up on the type, not on the instance.
</details>

<details><summary>What happens to hashing when a class defines `__eq__` but not `__hash__`?</summary>
`__hash__` is set to `None`, so instances are unhashable.
</details>

<details><summary>Why is a dict subclass with an overridden `__setitem__` unreliable?</summary>
Built-in methods such as `update` do not call it. Use `UserDict` or composition.
</details>

<details><summary>What does `super()` refer to in a multiple-inheritance chain?</summary>
The next class after the current one in the instance's MRO, not necessarily the declared parent.
</details>

<details><summary>What does `isinstance` check against a `runtime_checkable` protocol?</summary>
Only that the named attributes exist. It does not check signatures or types.
</details>

<details><summary>Why use `cls(...)` in an alternative constructor instead of the class name?</summary>
So that calling it on a subclass returns the subclass.
</details>

<details><summary>Which wins, a data descriptor or an instance attribute with the same name?</summary>
The data descriptor. A non-data descriptor loses to the instance attribute.
</details>

<details><summary>What should you reach for before a metaclass?</summary>
`__init_subclass__`, then a class decorator.
</details>
