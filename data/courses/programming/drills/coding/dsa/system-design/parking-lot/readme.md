---
title: Parking lot
summary: 'Design a multi-level car park that assigns spots, issues tickets and charges on exit; the prompt and what is in and out of scope.'
order: 217
kind: reading
section: Coding / Dsa / System design / Parking lot
source: original
---

# Parking lot

## Problem

A city wants software for a multi-storey car park. Drivers arrive at an entry gate, get a ticket, park, and pay at an
exit gate. Design the classes and the main operations: which spot a vehicle gets, how the ticket is created, how the
fee is computed and what happens when the lot is full.

## Scope

In scope:

- Several levels, each with spots of different sizes.
- Vehicles of different sizes: motorbike, car, van.
- A ticket on entry and a fee on exit based on time parked.
- Telling the entry gate whether any suitable spot is free.

Out of scope for this exercise:

- Real payment processing, number plate recognition, hardware for the barrier.
- Reservations made in advance, season passes and multi-site management.
- A user interface. Think in terms of methods like `enter(vehicle)` and `exit(ticket)`.

## Files

- [requirements.md](requirements.md): the questions worth asking and the answers this design settles on.
- [how to think about it](thinking.md): object model, spot allocation, concurrency, pricing and trade-offs.
