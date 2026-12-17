---
title: Credits expiry system
summary: 'Build a prepaid credit wallet whose grants expire, spend the soonest-expiring credits first, and replay out-of-order events correctly.'
order: 233
kind: drill
section: Coding / Implementation
track: coding
topic: implementation
difficulty: hard
timebox_min: 40
wiki:
- implementation
source: original
---

## Prompt

A cloud service sells prepaid credits. Build `CreditWallet` in three levels. Each level keeps the earlier ones
working. Times are integers (seconds) that are at least 0. Amounts are positive integers.

**Level 1: grants, spending and balance.**

- `grant(time, amount, expires_at)` adds a lot of `amount` credits at `time`. The lot can be used while
  `time <= now < expires_at`. A grant with `expires_at <= time` is already dead, so it is ignored.
- `spend(time, amount)` takes `amount` credits at `time`. It always takes from the lot that expires soonest. A spend
  is all or nothing: if the live balance at that moment is smaller than `amount`, the spend is rejected and changes
  nothing. Neither method returns anything.
- `balance(time)` returns the credits that are still usable at `time`, after every event at or before `time`.

**Level 2: events arrive out of order.** Calls may come in any order, and `balance` may be asked about any time, even
one earlier than a previous query. The wallet behaves as if all events were applied in time order. At the same time,
grants come before spends, and events of the same kind go in the order they were called. A spend is accepted or
rejected by that replay, so a late event can change the outcome of spends that were already counted. `balance(time)`
ignores events after `time`. A stream with thousands of events and a query after each one must not replay the whole
history for every query.

**Level 3: expiry forecast.** `expiring_within(time, window)` returns the credits usable at `time` whose lot expires
at or before `time + window`, assuming nothing more is spent after `time`.

Example:

```
w = CreditWallet()
w.grant(0, 100, 10)
w.grant(0, 50, 5)
w.spend(1, 30)
w.balance(1)             # 120: the spend took 30 from the lot that expires at 5, leaving 20 there
w.balance(5)             # 100: that lot is gone at its expiry time
w.expiring_within(1, 4)  # 20: only the lot expiring at 5 falls inside 1 + 4
w.spend(7, 120)          # rejected: only 100 credits are live at time 7, so nothing changes
w.balance(7)             # 100
```

## Starter

```python
class CreditWallet:
    def grant(self, time: int, amount: int, expires_at: int) -> None:
        raise NotImplementedError

    def spend(self, time: int, amount: int) -> None:
        raise NotImplementedError

    def balance(self, time: int) -> int:
        raise NotImplementedError

    def expiring_within(self, time: int, window: int) -> int:
        raise NotImplementedError
```

## Tests

Put your class above this block in a file and run it. Every assertion must pass.

```python
import random

# level 1: the example from the prompt
w = CreditWallet()
w.grant(0, 100, 10)
w.grant(0, 50, 5)
w.spend(1, 30)
assert w.balance(1) == 120
assert w.balance(4) == 120
# a lot is usable while now < expires_at, so it is gone at expires_at itself
assert w.balance(5) == 100
assert w.balance(9) == 100
assert w.balance(10) == 0
# soonest-expiring first: the spend left 20 in the lot that dies at 5
assert w.expiring_within(1, 4) == 20
assert w.expiring_within(1, 3) == 0
assert w.expiring_within(1, 9) == 120
w.spend(7, 50)
assert w.balance(7) == 50
w.spend(8, 120)
assert w.balance(8) == 50

# a spend is all or nothing, and it only sees live credits
w = CreditWallet()
w.grant(0, 10, 5)
w.grant(0, 10, 50)
w.spend(6, 15)
assert w.balance(6) == 10
w.spend(6, 10)
assert w.balance(6) == 0

# a grant that is already expired is ignored
w = CreditWallet()
w.grant(5, 10, 5)
w.grant(5, 10, 3)
assert w.balance(5) == 0 and w.expiring_within(5, 100) == 0

# level 2: a late spend changes which later spends are accepted
w = CreditWallet()
w.grant(0, 100, 10)
w.spend(6, 80)
w.spend(7, 50)  # rejected: only 20 left at this point
assert w.balance(7) == 20
w.spend(3, 30)  # arrives late and now comes first
assert w.balance(3) == 70
assert w.balance(6) == 70  # the spend of 80 at time 6 no longer fits
assert w.balance(7) == 20  # 70 - 50
# querying an earlier time after a later one
assert w.balance(2) == 100
# a late grant of a short-lived lot changes which credits the spends consume
w.grant(1, 25, 4)
assert w.balance(2) == 125
assert w.balance(3) == 95
assert w.balance(6) == 15
assert w.balance(7) == 15
assert w.balance(10) == 0
assert w.expiring_within(6, 4) == 15

# same time: grants first, whatever the call order
w = CreditWallet()
w.spend(5, 10)
w.grant(5, 10, 20)
assert w.balance(5) == 0
# same time, same kind: call order decides which spend fits
w = CreditWallet()
w.grant(0, 10, 50)
w.spend(3, 8)
w.spend(3, 5)
assert w.balance(3) == 2
w = CreditWallet()
w.grant(0, 10, 50)
w.spend(3, 5)
w.spend(3, 8)
assert w.balance(3) == 5
# events after the query time are ignored
w = CreditWallet()
w.grant(0, 10, 50)
w.grant(9, 100, 50)
assert w.balance(8) == 10 and w.balance(9) == 110


def slow(events, time):
    """Replay every event up to `time` from scratch. Returns the live lots as (expires_at, left)."""
    lots: list[list[int]] = []
    for when, kind, _, amount, expires in sorted(events):
        if when > time:
            break
        if kind == 0:
            if expires > when:
                lots.append([expires, amount])
            continue
        live = sorted((lot for lot in lots if lot[0] > when), key=lambda lot: lot[0])
        if sum(lot[1] for lot in live) < amount:
            continue
        need = amount
        for lot in live:
            take = min(need, lot[1])
            lot[1] -= take
            need -= take
    return [(lot[0], lot[1]) for lot in lots if lot[0] > time]


rng = random.Random(1)
for _ in range(400):
    w = CreditWallet()
    events: list[tuple[int, int, int, int, int]] = []
    for seq in range(rng.randint(1, 14)):
        when = rng.randint(0, 12)
        if rng.random() < 0.5:
            amount, expires = rng.randint(1, 20), when + rng.randint(-1, 10)
            w.grant(when, amount, expires)
            events.append((when, 0, seq, amount, expires))
        else:
            amount = rng.randint(1, 25)
            w.spend(when, amount)
            events.append((when, 1, seq, amount, 0))
        probe, window = rng.randint(0, 15), rng.randint(0, 8)
        lots = slow(events, probe)
        assert w.balance(probe) == sum(left for _, left in lots), events
        want = sum(left for expires, left in lots if expires <= probe + window)
        assert w.expiring_within(probe, window) == want, events

# 20,000 grants and spends with a query after each, plus a late event every 1,000 steps.
# Replaying the whole history for every query is 20,000 x 40,000 steps and takes minutes.
w = CreditWallet()
late = 0
for i in range(20_000):
    w.grant(i, 5, 10**9)
    w.spend(i, 3)
    if i >= 1000 and i % 1000 == 0:
        # a lot that lives for one second, arriving 300 seconds late; the spend at that time used it
        w.grant(i - 300, 1000, i - 299)
        late += 1
    assert w.balance(i) == 2 * (i + 1) + 3 * late, i
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

Think of `balance(t)` as the answer to a replay: take every event up to `t` in time order and apply it. What does a
replay need to remember, and which lot does a spend touch?

</details>

<details><summary>Hint 2</summary>

Keep the events sorted by `(time, kind, call number)`, and keep the lots in a heap ordered by expiry. Remember how
many events you have already replayed and the time you have reached. A normal stream only moves forward. When does
that saved state become wrong?

</details>

<details><summary>Hint 3</summary>

Insert each new event into the sorted list. If it lands before the replayed part, or its time is before the clock you
reached, reset the saved state to empty. A query replays only the events that are not yet applied, then drops lots
whose expiry is at or before the query time. Keep a running total so `balance` is O(1) after catching up.

</details>

## Solution

<details><summary>Solution: sorted events and an incremental replay</summary>

The wallet stores every event in a sorted list and replays it into a heap of lots keyed by expiry, so the top of the
heap is always the lot a spend should use. It remembers how far the replay has got. A query only replays the events
after that point, which makes a forward-moving stream cheap. An event that lands inside the replayed part, or a query
earlier than the clock, throws the saved state away and the next query replays from the start. A running total of live
credits answers `balance` and decides whether a spend fits.

```python
import bisect
import heapq

GRANT, SPEND = 0, 1


class CreditWallet:
    def __init__(self) -> None:
        # (time, kind, call number, amount, expires_at), sorted: grants before spends at equal time
        self._events: list[tuple[int, int, int, int, int]] = []
        self._calls = 0
        self._reset()

    def _reset(self) -> None:
        self._done = 0  # events[:done] are already replayed
        self._clock = 0
        self._lots: list[list[int]] = []  # heap of [expires_at, left]
        self._total = 0  # credits in live lots

    def _advance(self, time: int) -> None:
        self._clock = time
        while self._lots and self._lots[0][0] <= time:
            self._total -= heapq.heappop(self._lots)[1]

    def _apply(self, event: tuple[int, int, int, int, int]) -> None:
        time, kind, _, amount, expires_at = event
        self._advance(time)
        if kind == GRANT:
            if expires_at > time:
                heapq.heappush(self._lots, [expires_at, amount])
                self._total += amount
        elif amount <= self._total:
            self._total -= amount
            while amount:
                lot = self._lots[0]
                take = min(amount, lot[1])
                lot[1] -= take
                amount -= take
                if lot[1] == 0:
                    heapq.heappop(self._lots)

    def _add(self, event: tuple[int, int, int, int, int]) -> None:
        pos = bisect.bisect_left(self._events, event)
        self._events.insert(pos, event)
        self._calls += 1
        if pos < self._done or event[0] < self._clock:
            self._reset()

    def _catch_up(self, time: int) -> None:
        if time < self._clock:
            self._reset()
        while self._done < len(self._events) and self._events[self._done][0] <= time:
            self._apply(self._events[self._done])
            self._done += 1
        self._advance(time)

    def grant(self, time: int, amount: int, expires_at: int) -> None:
        self._add((time, GRANT, self._calls, amount, expires_at))

    def spend(self, time: int, amount: int) -> None:
        self._add((time, SPEND, self._calls, amount, 0))

    def balance(self, time: int) -> int:
        self._catch_up(time)
        return self._total

    def expiring_within(self, time: int, window: int) -> int:
        self._catch_up(time)
        return sum(left for expires_at, left in self._lots if expires_at <= time + window)
```

**Complexity**: a forward-moving stream costs O(log n) per event and per query. A late event costs one replay of O(n
log n) on the next query, so a stream with k late events costs O(k n log n). `expiring_within` is O(lots).

</details>

## Notes

- **Common slip**: treating a lot as usable at its `expires_at` (`<` where `<=` is needed when dropping lots). The
  checks of `balance(5)` and `balance(10)` in the first example catch it.
- **Another slip**: applying events in call order, which the late-spend example catches, or letting a late event leave
  the saved replay in place, which the random comparison catches.
- **Follow-up**: replaying everything after each late event is wasteful when late events are common. How would you
  save checkpoints of the lot heap every few hundred events and restart from the latest one before the late event?
- **Follow-up**: how would you add a `refund` that puts credits back into the lot they came from?
