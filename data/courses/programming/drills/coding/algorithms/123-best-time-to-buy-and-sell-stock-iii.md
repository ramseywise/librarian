---
title: LC 123 — Best Time to Buy and Sell Stock III
summary: 'Find the best profit from at most two non-overlapping buy and sell trades on a daily price list, using a four-state dynamic program in one pass.'
order: 53
kind: drill
section: Coding / Algorithms
track: coding
topic: algorithms
difficulty: hard
timebox_min: 40
wiki:
- dynamic-programming
url: https://leetcode.com/problems/best-time-to-buy-and-sell-stock-iii/
source: original
---

## Prompt

A trader tracks the daily price of a barrel of olive oil. She may make at most two trades. A trade is one purchase
followed by one sale of the same barrel. She can hold only one barrel at a time, so she must sell the first barrel
before buying the second. Selling and buying again on the same day is allowed. This is the "at most two transactions"
stock problem.

Write `best_two_trades(prices)` returning the largest total profit.

- She may make one trade or none, if that is better. The answer is never negative.
- There can be 200,000 prices, so trying every split point and scanning each side is too slow. Aim for one pass.
- An empty list returns 0. Don't change the input.

Example: `best_two_trades([2, 8, 5, 12])` is `13`. Buy at 2 and sell at 8 for 6, then buy at 5 and sell at 12 for 7.
One trade from 2 to 12 earns only 10.

## Starter

```python
def best_two_trades(prices: list[int]) -> int:
    raise NotImplementedError
```

## Tests

Put your function above this block in a file and run it. Every assertion must pass.

```python
import random

assert best_two_trades([2, 8, 5, 12]) == 13
# nothing to trade
assert best_two_trades([]) == 0
assert best_two_trades([6]) == 0
# prices only fall
assert best_two_trades([9, 6, 3]) == 0
# one trade is enough, and a second would only lose money
assert best_two_trades([1, 2, 3, 4, 5]) == 4
# a small dip between two rises is still worth splitting on: 9 + 2 beats the single trade of 10
assert best_two_trades([1, 10, 9, 11]) == 11
# two separate humps, the second one smaller
assert best_two_trades([1, 6, 2, 4]) == 7
# the second trade is the only good one after an early drop
assert best_two_trades([7, 5, 3, 9, 1, 2]) == 7
# sell and buy again on the same day
assert best_two_trades([1, 5, 5, 9]) == 8


def slow(prices):
    best = 0
    n = len(prices)
    for i in range(n):
        for j in range(i, n):
            for k in range(j, n):
                for m in range(k, n):
                    best = max(best, prices[j] - prices[i] + prices[m] - prices[k])
    return best


rng = random.Random(0)
for _ in range(500):
    prices = [rng.randint(0, 15) for _ in range(rng.randint(0, 9))]
    copy = prices[:]
    assert best_two_trades(prices) == slow(prices), prices
    assert prices == copy
# two long rises of 99,999 each: a split-point search with a scan per split is 40 billion steps
big = list(range(100_000)) + list(range(100_000))
assert best_two_trades(big) == 199_998
```

## Hints

One at a time. Open the next only after trying with the last.

<details><summary>Hint 1</summary>

At any moment the trader is in one of four situations: before the first purchase, holding the first barrel, between
trades, or holding the second barrel. What is the best cash balance you can have in each, up to today?

</details>

<details><summary>Hint 2</summary>

Name the best balances `buy1`, `sell1`, `buy2`, `sell2`. Buying spends money, so `buy1` is the best of `-price` so
far. Each state is reached from the one before it plus today's price, or it stays as it was. What does `buy2` build
on?

</details>

<details><summary>Hint 3</summary>

Start with `buy1 = buy2 = -infinity` and `sell1 = sell2 = 0`. For each price: `buy1 = max(buy1, -price)`,
`sell1 = max(sell1, buy1 + price)`, `buy2 = max(buy2, sell1 - price)`, `sell2 = max(sell2, buy2 + price)`. Return
`sell2`.

</details>

## Solution

<details><summary>Solution: four running balances</summary>

Each variable holds the best cash balance for a stage of the plan, given the prices seen so far. Moving to a new day,
a stage either stays as it was or is entered today from the previous stage. Updating them in order lets a stage use
the value of the stage before it from the same day, which is what allows selling and buying again on one day. The
second purchase starts from the first sale's profit, so the two trades add up. Because `sell1` and `sell2` start at 0,
doing fewer than two trades is covered.

```python
def best_two_trades(prices: list[int]) -> int:
    buy1 = buy2 = float("-inf")
    sell1 = sell2 = 0
    for price in prices:
        buy1 = max(buy1, -price)
        sell1 = max(sell1, buy1 + price)
        buy2 = max(buy2, sell1 - price)
        sell2 = max(sell2, buy2 + price)
    return sell2
```

**Complexity**: O(n) time, one pass. O(1) memory.

</details>

## Notes

- **Common slip**: buying the second barrel from `-price` instead of `sell1 - price`. The second trade then ignores
  the first one's profit and the answer is just the best single trade. `[2, 8, 5, 12]` catches it.
- **Another slip**: picking the best single trade and then the best of what is left. The example shows why that loses.
- **Follow-up**: generalise to at most `k` trades. Keep two arrays of length `k + 1` and note how this solution is the
  case `k = 2`.
- Similar problem: [LeetCode 123](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-iii/).
