"""List the nodes reachable from a start node in depth-first order, using an explicit stack."""

import random


def visit_order(graph: dict[str, list[str]], start: str) -> list[str]:
    order: list[str] = []
    seen: set[str] = set()
    stack = [start]
    while stack:
        node = stack.pop()
        if node in seen:  # the same node can be pushed twice before it is first popped
            continue
        seen.add(node)
        order.append(node)
        # push in reverse so the first listed neighbour is popped first
        stack.extend(reversed(graph.get(node, [])))
    return order


def _recursive(graph: dict[str, list[str]], start: str) -> list[str]:
    order: list[str] = []
    seen: set[str] = set()

    def go(node: str) -> None:
        seen.add(node)
        order.append(node)
        for nxt in graph.get(node, []):
            if nxt not in seen:
                go(nxt)

    go(start)
    return order


if __name__ == "__main__":
    g = {"a": ["b", "c"], "b": ["d"], "c": ["d", "e"], "d": ["a"], "e": [], "f": ["a"]}
    assert visit_order(g, "a") == ["a", "b", "d", "c", "e"]
    assert visit_order(g, "f") == ["f", "a", "b", "d", "c", "e"]
    assert visit_order(g, "e") == ["e"]
    assert visit_order({}, "x") == ["x"]
    assert visit_order({"p": ["p"]}, "p") == ["p"]
    rng = random.Random(4)
    names = "abcdefg"
    for _ in range(300):
        graph = {n: [rng.choice(names) for _ in range(rng.randint(0, 3))] for n in names}
        start = rng.choice(names)
        assert visit_order(graph, start) == _recursive(graph, start)
    print("ok")
