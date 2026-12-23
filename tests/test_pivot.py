"""Guards against counting referrals as detections and leaking unscored rows."""

from scripts.pivot_audit import detected, split
from scripts.pivot_score import metrics


def test_empty_denominators_and_abstention() -> None:
    assert metrics([], False)["accept"]["risk"]["value"] is None
    actions = dict.fromkeys(
        ["accept", "abstain", "E", "B", "orphan", "visual", "combined"], "R"
    )
    outcome = metrics([dict(doc="1", correct=False, actions=actions)], True)["abstain"]
    assert outcome["risk"]["value"] is None and outcome["risk"]["valid"] == 0
    assert outcome["recall"]["value"] == 0 and outcome["precision"]["value"] is None
    assert outcome["abstention"]["value"] == 1


def test_split_and_degenerate_crop() -> None:
    assert split("1-1") == split("1-2") == "dev"
    assert split("11-1") == "test"
    assert detected({"crop": {}}) == (0, 0, 0, 0)
    assert detected({"crop": {"pixels": [12, 13, 60, 80]}, "warnings": []}) == (
        22,
        23,
        50,
        70,
    )
