---
title: Parking lot requirements
summary: 'Questions to ask before designing the parking lot, and the requirements the sample design settles on.'
order: 218
kind: reading
section: Coding / Dsa / System design / Parking lot
source: original
---

# Parking lot requirements

Asking questions first is part of the exercise. Below are the questions that change the design, and the answer the
sample design in [thinking.md](thinking.md) assumes. In a real interview, the interviewer's answer wins.

## Clarifying questions

| Question | Why it matters | Settled answer |
|---|---|---|
| What vehicle types exist? | Decides spot sizes and fit rules | Motorbike, car, van |
| Can a small vehicle use a bigger spot? | Changes allocation | Yes, never a bigger vehicle in a smaller spot |
| How many levels, how many spots? | Scale of the search for a free spot | A few levels, hundreds of spots each |
| Is the fee by the hour or by the minute? | Rounding rules for pricing | Per started hour, with a daily cap |
| Same rates for all vehicles? | Pricing strategy | Rate depends on vehicle size |
| What if a ticket is lost? | Exit flow | Charge the daily cap, out of scope to automate |
| Does the lot ever refuse entry? | Behaviour when full | Yes, the gate shows "full" for that vehicle size |
| Several entry gates at once? | Concurrency | Yes, two entries and two exits |
| Do we need to survive restarts? | Persistence | Tickets are stored in a durable table, spots can be rebuilt |

## Settled requirements

Functional:

1. `enter(vehicle)` returns a ticket and a spot, or reports that no spot fits.
2. `exit(ticket)` returns the fee and frees the spot.
3. `available(vehicleSize)` returns the number of free spots a vehicle of that size could use.
4. A spot is never given to two vehicles at once.

Non-functional:

- Finding a spot should not scan every spot on every entry.
- Two gates acting at the same moment must not double-allocate.
- Pricing rules can change without changing the allocation code.
