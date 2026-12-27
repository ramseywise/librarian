"""A small adjacency-list graph, directed or undirected, for experiments; the solutions do not import it."""


class Graph:
    def __init__(self, directed: bool = False) -> None:
        self.directed = directed
        self._adjacent: dict[str, list[str]] = {}

    def add_edge(self, source: str, target: str) -> None:
        self._adjacent.setdefault(source, []).append(target)
        self._adjacent.setdefault(target, [])
        if not self.directed and source != target:
            self._adjacent[target].append(source)

    def neighbours(self, vertex: str) -> list[str]:
        return list(self._adjacent.get(vertex, []))  # a copy, so callers cannot edit the graph

    def vertices(self) -> list[str]:
        return list(self._adjacent)


if __name__ == "__main__":
    undirected = Graph()
    undirected.add_edge("a", "b")
    undirected.add_edge("b", "c")
    assert undirected.neighbours("b") == ["a", "c"]
    assert undirected.neighbours("a") == ["b"]
    assert undirected.vertices() == ["a", "b", "c"]
    directed = Graph(directed=True)
    directed.add_edge("a", "b")
    directed.add_edge("a", "c")
    assert directed.neighbours("a") == ["b", "c"]
    assert directed.neighbours("b") == []
    assert directed.neighbours("zzz") == []
    assert directed.vertices() == ["a", "b", "c"]
    directed.neighbours("a").append("x")
    assert directed.neighbours("a") == ["b", "c"]
    loop = Graph()
    loop.add_edge("s", "s")
    assert loop.neighbours("s") == ["s"]
    print("ok")
