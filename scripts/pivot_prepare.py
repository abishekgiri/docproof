"""Only local receipts and source crops enter the rendering experiment."""

import json

from docproof.review_store import obj, preview
from scripts.external_eval import ROOT, dataset
from scripts.pivot_detect import OUT

PROBES = {
    0: ("x_2", "y=x_2-2x-1"),
    4: ("swap", r"\frac{1-x^4}{x^3+3x}"),
    20: ("sign", "x^2-2x"),
    121: ("scope", r"\sqrt{b}_n"),
    62: ("matrix", r"\begin{matrix}1\\-1\\0\\0\end{matrix}"),
    128: ("rows", r"\begin{matrix}a=b\\c=d\end{matrix}"),
}


def prepare() -> None:
    tasks = {}
    for page in dataset()["pages"]:
        for path in (ROOT / "replica" / page["id"]).glob("A*/report.json"):
            r = obj(path.read_bytes())
            k = path.parent.name
            raw = r["receipt"]["recognition"]["raw"]
            jobs = {k: raw}
            if int(k[1:]) in PROBES:
                name, alt = PROBES[int(k[1:])]
                jobs[name] = alt
                if name in ("matrix", "rows"):
                    jobs[name + "short"] = alt.replace(r"\\0\end", r"\end").replace(
                        r"\\c=d", ""
                    )
            for key, value in jobs.items():
                e = preview(value, "inline")
                if e.validation:
                    tasks[key] = e.xml
    with (OUT / "tasks.json").open("x") as f:
        json.dump(tasks, f)


if __name__ == "__main__":
    prepare()
