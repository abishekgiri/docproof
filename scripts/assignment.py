"""Bounded research assignment with exact binary weights and lexical ties."""

import networkx as nx

from docproof.evidence import Box
from docproof.math_evaluation import iou


def assign(pred: list[Box], refs: list[Box], threshold: float) -> dict[int, int]:
    n, m = len(pred), len(refs)
    if n > 100 or m > 200 or not 0 < threshold <= 1:
        raise ValueError("Invalid page size or threshold")
    graph = nx.Graph()
    # Every binary64 denominator is a power of two. Reserve one base-(m+1)
    # digit per prediction, earlier matches and smaller indices preferred.
    base = m + 1
    scale = base**n
    for i, p in enumerate(pred):
        place = base ** (n - i - 1)
        for j, r in enumerate(refs):
            score = iou(p, r)
            if score >= threshold:
                a, b = score.as_integer_ratio()
                weight = ((a << 1074) // b) * scale + (m - j) * place
                graph.add_edge(i, n + j, weight=weight)
    pairs = nx.max_weight_matching(graph, maxcardinality=True)
    return dict(sorted((min(x, y), max(x, y) - n) for x, y in pairs))
