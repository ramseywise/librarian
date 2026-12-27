---
title: Amazon locker
summary: 'Design a parcel locker bank with different door sizes, one-time pickup codes and expiry, and run a compact Java model of it.'
order: 213
kind: reading
section: Coding / Dsa / System design / Amazon locker
source: original
---

# Amazon locker

## Problem

A courier drops parcels into a bank of lockers in a station hall. Recipients collect them with a code. Design the
model.

- The bank has doors of three sizes: small, medium, large.
- A courier deposits a parcel of a given size. The system picks the smallest free door that fits and returns a
  six-digit code. If no door fits, it refuses the parcel.
- A recipient enters the code to open the door and take the parcel. Each code works once.
- A parcel is held for a fixed number of days. After that the code stops working and a clean-up step returns the
  parcel to the courier and frees the door.

## Run it

The reference model is [AmazonLocker.java](AmazonLocker.java). It runs as one source file, no build step:

```
java AmazonLocker.java
```

It needs Java 16 or newer (it uses a record) and prints `ok` when its checks pass.

## Example

A bank with one door of each size and a hold time of 3 days. Deposit three small parcels on day 0. The first takes the
small door, the second the medium door, the third the large door, and a fourth is refused. A recipient collecting the
first parcel on day 1 frees the small door. A code for a parcel held since day 0 is accepted on day 3 and refused on
day 4.

## Files

- [AmazonLocker.java](AmazonLocker.java)
- [how to think about it](thinking.md)
