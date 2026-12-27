---
title: 'Minimum platforms: how to think about it'
summary: 'Why sorting arrivals and departures independently and sweeping with a counter gives the peak count.'
order: 123
kind: reading
section: Coding / Dsa / Arrays and strings / Minimum platforms
source: original
---

# Minimum platforms: how to think about it

## Start from the obvious

For each arrival minute, count how many buses are in the depot at that minute: those with
`arrival <= t < departure`. The largest count over all arrival minutes is the answer. That is O(n^2), because each
count scans all n buses.

## The idea

The number of bays needed is the peak number of buses present at one moment, and the peak can only rise at an arrival.
So you need only know, at each arrival, how many earlier buses have not left yet. That does not depend on which bus
leaves, only on how many departure times are at or before this minute.

Sort arrivals and sort departures as two separate lists. Walk through arrivals in order. Before admitting the bus,
remove every departure that is at or before the current minute. Pairing a departure with the wrong arrival does no harm:
what you track is a count, and the count of buses present at time t is (arrivals up to t) minus (departures up to t).

## Walk through

Arrivals sorted: `5, 10, 12, 30, 31`. Departures sorted: `14, 20, 33, 35, 40`.

| arrival | departures freed | buses in | peak |
|---------|------------------|----------|------|
| 5 | none | 1 | 1 |
| 10 | none | 2 | 2 |
| 12 | none (14 > 12) | 3 | 3 |
| 30 | 14, 20 | 2 | 3 |
| 31 | none (33 > 31) | 3 | 3 |

The peak of 3 is reached at minute 12 and again at 31.

## Cost

O(n log n) time for n buses, from the two sorts; the sweep is O(n). O(n) space for the sorted copies.

## Slips

- Sorting arrivals and departures as pairs. Sorting each list on its own is both correct and simpler.
- Freeing a bay only when `departure < arrival`. A bus leaving at the same minute must free its bay, so use `<=`.
- Reading past the end of the departure list. It cannot happen here, because a bus's own departure is later than its
  arrival, so there is always one left to stop the loop.
- Returning the final count instead of the peak. The count at the end is usually 1 or 0.

## Go further

- How would you also say which bay each bus gets?
- If times are minutes in a day (0 to 1439), can you avoid sorting?
