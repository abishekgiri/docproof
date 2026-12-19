"""Exact fixed-threshold matching for the small annotated research sheets."""

from .evidence import Box


def area(b: Box) -> float:
    return max(0, b[2] - b[0]) * max(0, b[3] - b[1])


def intersection(a: Box, b: Box) -> float:
    return area((max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])))


def iou(a: Box, b: Box) -> float:
    common = intersection(a, b)
    union = area(a) + area(b) - common
    return common / union if union else 0.0


def ratio(n: float, d: float) -> float | None:
    return n / d if d else None


def match(pred: list[Box], refs: list[Box], threshold: float) -> dict[int, int]:
    """Mask of used references -> best IoU sum and lexicographic pairs."""
    if len(refs) > 12 or len(pred) > 100 or not 0 < threshold <= 1:
        raise ValueError("Invalid evaluation size or threshold")
    states: dict[int, tuple[float, tuple[tuple[int, int], ...]]] = {0: (0.0, ())}
    for i, box in enumerate(pred):
        edges = [(j, s) for j, b in enumerate(refs) if (s := iou(box, b)) >= threshold]
        if not edges:
            continue
        for mask, (score, pairs) in list(states.items()):
            for j, s in edges:
                key = mask | 1 << j
                if key == mask:
                    continue
                proposal = (score + s, pairs + ((i, j),))
                if (
                    key not in states
                    or proposal[0] > states[key][0]
                    or (proposal[0] == states[key][0] and proposal[1] < states[key][1])
                ):
                    states[key] = proposal
    return dict(min(states.values(), key=lambda v: (-len(v[1]), -v[0], v[1]))[1])


def duplicates(
    pred: list[Box], refs: list[Box], pairs: dict[int, int], threshold: float
) -> list[int]:
    return [
        i
        for i, b in enumerate(pred)
        if i not in pairs and any(iou(b, refs[j]) >= threshold for j in pairs.values())
    ]
