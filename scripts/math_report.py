"""Aggregate measurements and audit neighboring ink without rerunning detection."""

import json
from pathlib import Path
from typing import Any

from docproof.math_evaluation import intersection


def report() -> dict[str, Any]:
    summary: dict[str, Any] = {}
    for split in ("dev", "held"):
        folder = Path(f"outputs/{split}-v1")
        results = json.loads((folder / "results.json").read_bytes())
        for mode, record in results.items():
            neighbors = []
            for name, page in record["pages"].items():
                data = json.loads((folder / mode / f"{name}.json").read_bytes())
                for index in page["50"]["pairs"]:
                    item = data["pages"][0]["candidates"][int(index)]
                    if not item["crop"]:
                        continue
                    extra = [
                        c["index"]
                        for c in data["source"]["pages"][0]["characters"]
                        if c["index"] not in item["indices"]
                        and c["box"]
                        and c["char"]
                        and not c["char"].isspace()
                        and intersection(c["box"], item["crop"]["pdf_box"])
                    ]
                    if extra:
                        neighbors.append([name, item["id"], extra])
            record["posthoc_nonmember_intersections_50"] = neighbors
        summary[split] = results
    return summary


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
