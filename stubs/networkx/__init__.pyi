"""Integer-node subset exercised against NetworkX 3.7."""

class Graph:
    def add_edge(self, u: int, v: int, *, weight: int) -> None: ...

def max_weight_matching(
    graph: Graph, *, maxcardinality: bool
) -> set[tuple[int, int]]: ...
