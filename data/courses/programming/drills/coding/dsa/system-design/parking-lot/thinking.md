---
title: Parking lot
summary: 'A worked parking lot design: object model, spot allocation, concurrency, pricing and the trade-offs behind each choice.'
order: 219
kind: reading
section: Coding / Dsa / System design / Parking lot
source: original
---

# Parking lot: how to think about it

## Object model

Start with nouns from the prompt and give each one a single job.

- `ParkingLot`: the facade. Owns the levels, a ticket table and a pricing policy. Offers `enter`, `exit` and
  `available`.
- `Level`: a floor. Owns its spots and answers "give me a free spot that fits this size".
- `Spot`: has an id, a size and an occupied flag. `fits(vehicle)` is the only rule: spot size at least vehicle size.
- `Vehicle`: a plate and a size (`MOTORBIKE`, `CAR`, `VAN`). An enum with an order is enough; subclasses per vehicle
  add nothing.
- `Ticket`: an id, the plate, the spot id and the entry time. A value object, never edited; `exit` removes it from the
  table of open tickets.
- `PricingPolicy`: an interface with `fee(size, entry, exit)`. The lot holds one and calls it, so rates change without
  touching allocation.

## Spot allocation

The simple way is to scan the levels for the first free fitting spot. That is O(spots) per entry. It is a fine answer
for hundreds of spots and you should say so, then offer the better one.

Keep, for each spot size, a queue of free spot ids. To park a vehicle, try the smallest size that fits first, then
larger ones, and poll the first non-empty queue: O(1) per attempt. On exit, push the id back on its queue. Preferring
the smallest fit keeps big spots for vans. The cost is that the queues must stay in step with the occupied flags, so
only the lot changes them, in one place.

## Concurrency

Two entry gates can both see the last free spot. The lot must make "take a spot" atomic. The easy fix is one lock
around `enter` and `exit`; at this scale entries are seconds apart and the critical section is a queue poll, so a
single lock is enough. A finer design locks per size queue, or uses a concurrent queue so a poll can only succeed
once. Whatever you pick, the ticket is created after the spot is taken, and a failed ticket write returns the spot to
its queue.

## Pricing

Fee is a function of vehicle size and time parked, so it belongs in a policy object. A policy for this exercise: round
the duration up to started hours, multiply by a per-size hourly rate, cap at a daily maximum. Rounding up and the cap
are the two rules interviewers like to probe, so pin them down in requirements. Store the ticket's entry time, not a
computed fee, so a rate change affects only new tickets if you choose to version the policy.

## Trade-offs

- Preferring the smallest fit keeps van spots free for longer, but once the small spots are gone, motorbikes and cars
  still spill into them. The lot can then be full for vans while cars fit, so count availability per vehicle size.
- Storing occupancy on `Spot` and in the free queues duplicates state. It is faster. Both are lost on a restart, so
  rebuild them from the durable ticket table: a spot with an open ticket is occupied, and the rest are free.
- One lot-wide lock is simple and correct. It limits throughput only if entries become frequent.
- Subclassing `Vehicle` by type looks natural, but the only difference is a size, so data beats inheritance here.

## Slips

- Letting a motorbike take a van spot while a car queues, then reporting the lot as full.
- Computing the fee from the wall clock inside `fee`, which makes it hard to test. Pass the times in.
- Freeing a spot on `exit` without checking that the ticket is still in the open table. A second exit with the same
  ticket would free a spot that now holds another vehicle.
