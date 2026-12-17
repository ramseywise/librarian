"""Fewest hops between two stops of a one-way network, found with a breadth-first search."""

import random
from collections import deque


def fewest_hops(network: dict[str, list[str]], start: str, goal: str) -> int:
    if start == goal:
        return 0
    seen = {start}
    queue = deque([(start, 0)])
    while queue:
        stop, hops = queue.popleft()
        for nxt in network.get(stop, []):
            if nxt in seen:
                continue
            if nxt == goal:
                # the first time the goal is reached is by the shortest route, as the queue is in hop order
                return hops + 1
            seen.add(nxt)
            queue.append((nxt, hops + 1))
    return -1


def _brute(network: dict[str, list[str]], here: str, goal: str, visited: frozenset[str]) -> int:
    if here == goal:
        return 0
    best = -1
    for nxt in network.get(here, []):
        if nxt in visited:
            continue
        sub = _brute(network, nxt, goal, visited | {nxt})
        if sub >= 0 and (best < 0 or sub + 1 < best):
            best = sub + 1
    return best


if __name__ == "__main__":
    net = {"A": ["B", "C"], "B": ["D"], "C": ["D", "E"], "D": ["F"], "E": ["F"], "F": [], "G": ["A"]}
    assert fewest_hops(net, "A", "F") == 3
    assert fewest_hops(net, "A", "C") == 1
    assert fewest_hops(net, "A", "A") == 0
    assert fewest_hops(net, "F", "A") == -1
    assert fewest_hops(net, "A", "G") == -1
    assert fewest_hops(net, "G", "F") == 4
    assert fewest_hops({}, "x", "y") == -1
    rng = random.Random(2)
    names = "abcdef"
    for _ in range(300):
        graph = {n: rng.sample(names, rng.randint(0, 3)) for n in names}
        a, b = rng.choice(names), rng.choice(names)
        assert fewest_hops(graph, a, b) == _brute(graph, a, b, frozenset([a])), (graph, a, b)
    print("ok")
