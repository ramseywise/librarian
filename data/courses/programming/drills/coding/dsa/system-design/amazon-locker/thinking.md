---
title: Amazon locker
summary: 'The locker model reduces to a free-door search, a code index and a clock: three small decisions that make the rest easy.'
order: 214
kind: reading
section: Coding / Dsa / System design / Amazon locker
source: original
---

# Amazon locker: how to think about it

## Model

Look for the entity that has state. Here it is the door, so `Compartment` has an id, a size and at most one `Deposit`.
A `Deposit` is an immutable record of parcel id, pickup code and the last day it can be collected. "Occupied" is just
"deposit is not null", so there is no flag to keep in sync. The `AmazonLocker` class owns the list of doors and a map
from code to door.

## Allocation

Rule: choose the smallest free door whose size is at least the parcel's. A linear scan over the doors keeps the best
candidate seen so far. With tens of doors that is plenty. If a bank had thousands, keep one free list per size and
take from the smallest non-empty list that fits, the same idea as in the [parking lot](../parking-lot/thinking.md).

Using a bigger door for a small parcel is allowed, because refusing a parcel while a larger door sits empty is worse
for everyone. The cost is that large parcels may later find only small doors free. The model accepts that and says so.

## Codes

A code identifies one deposit. The model draws random six-digit numbers and redraws on a clash with a live code, so
codes are unique among parcels currently inside. The map from code to door makes pickup O(1). When the parcel leaves,
the code is removed, which is what makes it single use. In a real system the code would be hard to guess and rate
limited; here the random source is seeded so a test is repeatable.

## Time

Expiry needs a clock. The model takes `today` as a plain day number argument on `deposit`, `pickup` and
`collectExpired`, so a test controls time without waiting or mocking. A deposit made on day d with a hold of h days is
valid through day d + h and refused from day d + h + 1. Clean-up is a separate call: a code that has expired is
refused at pickup, but the door stays occupied until `collectExpired` removes it and returns the parcel ids to the
courier.

## Trade-offs

- Single-threaded for clarity. A real locker needs one lock per bank so two couriers cannot take the same door.
- The code index and the doors hold the same fact in two places. `release` is the only method that clears both.
- Expired parcels free a door only on clean-up, which keeps pickup simple but needs a scheduled job.

## Slips

- Marking the door free before removing its code, which lets a second use of the code reach a closed door.
- Comparing sizes by their names instead of their order. The enum order is what encodes "fits".
- Treating the last valid day as expired, an off-by-one in the comparison.
