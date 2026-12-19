import pytest

from docproof.evidence import Box
from docproof.math_evaluation import duplicates, iou, match, ratio
from scripts.evaluate_math import measure, summarize


def test_overlap_and_thresholds() -> None:
    box: Box = (0, 0, 3, 2)
    shifted: Box = (1, 0, 4, 2)
    assert iou(box, shifted) == 0.5
    assert iou(box, box) == 1
    assert iou(box, (3, 0, 4, 2)) == 0
    assert match([box], [shifted], 0.5) == {0: 0}
    assert match([box], [shifted], 0.75) == {}
    with pytest.raises(ValueError):
        match([], [box] * 13, 0.5)


def test_cardinality_then_overlap_and_duplicates() -> None:
    a: Box = (0, 0, 10, 10)
    b: Box = (4, 0, 14, 10)
    middle: Box = (1, 0, 11, 10)
    assert match([middle, a], [a, b], 0.5) == {0: 1, 1: 0}
    assert match([middle, a], [a], 0.5) == {1: 0}
    pairs = match([a, a], [a], 0.5)
    assert pairs == {0: 0}
    assert duplicates([a, a], [a], pairs, 0.5) == [1]


def test_missed_component_despite_match() -> None:
    label = dict(
        box=(0, 0, 10, 10),
        critical=[(9, 0, 10, 1)],
        kind="INLINE",
        medium="text",
        complexity="simple",
        equation_number=None,
    )
    item = dict(box=(0, 0, 8, 10), kind="INLINE", crop=dict(pdf_box=(0, 0, 8, 10)))
    metrics = summarize([measure([item], [label], 0.5)])
    assert metrics["recall"] == 1
    assert metrics["complete_matched"] == 0
    assert metrics["critical_lost"] == 1
    assert metrics["means"]["coverage"] == 0.8
    empty = summarize([measure([], [], 0.5)])
    assert ratio(1, 0) is None and empty["f1"] is None and empty["precision"] is None
    assert empty["means"]["iou"] is None
