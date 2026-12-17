---
title: LC 121 — Best Time to Buy and Sell Stock
summary: 'Find the biggest gain from buying on one day and selling on a later day from a list of daily prices, in a single pass tracking the lowest price so far.'
order: 52
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: easy
timebox_min: 15
wiki:
- dynamic-programming
url: https://leetcode.com/problems/best-time-to-buy-and-sell-stock/
source: original
---

## Prompt

A market stall sells concert tickets, and the resale price changes every day. You can buy one ticket on one day and
sell it on a later day, and you want the largest profit. This is the single buy and sell problem on a price series.

Write `best_resale(prices)` returning the largest profit from one purchase followed by one sale.

- You must buy before you sell. Buying and selling on the same day gains nothing.
- If no purchase can make a profit, such as prices that only fall, return 0. You are allowed to do nothing.
- There can be a million prices, so checking every pair of days is too slow. Aim for one pass.
- An empty list returns 0. Don't change the input.

Example: `best_resale([12, 8, 15, 9, 20, 6])` is `12`. Buy at 8 on day 1 and sell at 20 on day 4. The gap between the
overall highest price (20) and the overall lowest (6) is 14, but the 6 comes after the 20, so it cannot be used.

## Starter

```python
def best_resale(prices: list[int]) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert best_resale([12, 8, 15, 9, 20, 6]) == 12
# nothing to trade
assert best_resale([]) == 0
assert best_resale([5]) == 0
# prices only fall: do nothing
assert best_resale([9, 7, 4, 1]) == 0
# prices only rise: buy first, sell last
assert best_resale([1, 3, 6, 10]) == 9
# the lowest price comes after the highest one
assert best_resale([10, 1]) == 0
assert best_resale([3, 9, 1, 2]) == 6
# the best trade does not start at the global minimum
assert best_resale([10, 2, 11, 1, 5]) == 9
# equal prices
assert best_resale([4, 4, 4]) == 0


def slow(prices):
    best = 0
    for i in range(len(prices)):
        for j in range(i + 1, len(prices)):
            best = max(best, prices[j] - prices[i])
    return best


rng = random.Random(0)
for _ in range(500):
    prices = [rng.randint(0, 20) for _ in range(rng.randint(0, 12))]
    copy = prices[:]
    assert best_resale(prices) == slow(prices), prices
    assert prices == copy
# a million prices: checking every pair is about 500 billion steps
big = [10**6 - i for i in range(500_000)] + list(range(1, 500_001))
assert best_resale(big) == 499_999
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

For each possible selling day, which buying day would you want? Think only about the days before it.

</details>

<details><summary>Hint 2</summary>

The best buy for a given selling day is the lowest price seen so far. You can keep that as a single number while you
move along the list. What is the profit if you sell today?

</details>

<details><summary>Hint 3</summary>

Set `lowest` to infinity and `best` to 0. For each price: `best = max(best, price - lowest)`, then
`lowest = min(lowest, price)`. Return `best`.

</details>

## Solution

<details><summary>Solution: lowest price so far</summary>

Every sale happens on some day, and for that day the best purchase is the cheapest earlier day. Tracking the minimum
as you scan gives that purchase in constant time. The profit for each day is the price minus that minimum, and the
answer is the best of them. Starting `best` at 0 covers the case where every trade would lose money.

```python
def best_resale(prices: list[int]) -> int:
    best = 0
    lowest = float("inf")
    for price in prices:
        best = max(best, price - lowest)
        lowest = min(lowest, price)
    return best
```

**Complexity**: O(n) time, one pass. O(1) memory.

</details>

## Notes

- **Common slip**: subtracting the overall minimum from the overall maximum, ignoring which comes first.
  `[12, 8, 15, 9, 20, 6]` catches it.
- **Follow-up**: how would you also return the buy day and the sell day?
- **Follow-up**: with at most two trades the single scan is not enough. See [LC 123 — Best Time to Buy and Sell Stock
  III](123-best-time-to-buy-and-sell-stock-iii.md).
- Similar problem: [LeetCode 121](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/).
