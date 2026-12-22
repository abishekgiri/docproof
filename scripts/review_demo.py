"""Reproducible local demonstrations. All authored decisions are simulations."""

import json
import sys
from pathlib import Path

from reportlab.pdfgen.canvas import Canvas

from docproof.math_evidence import encode
from docproof.review_export import coverage, export, mapping
from docproof.review_store import append, history, package, prepare
from docproof.review_ui import METRICS
from docproof.source_region import Record, Rect, Region, bind, capture, digest


def load(path: Path) -> Record:
    data: Record = json.loads(path.read_bytes())
    return data


def put(
    folder: Path,
    key: str,
    kind: str,
    receipt: Record,
    crop: bytes,
    report: bytes | None = None,
) -> Record:
    target = folder / key
    target.mkdir()
    data = encode(receipt)
    (target / "receipt.json").write_bytes(data)
    (target / "crop.png").write_bytes(crop)
    row: Record = dict(id=key, kind=kind, pin=digest(data))
    if report:
        row["report"] = digest(report)
    return row


def legacy(name: str, folder: Path) -> tuple[Path, Record]:
    source = Path("outputs/ink3") / (name + ".pdf")
    base = next(Path("outputs").glob("*23/D/" + name + ".json"))
    loc = load(base)
    sha = digest(source.read_bytes())
    assert loc["document"]["sha256"] == sha
    reports = {}
    for row in load(Path("docs/research/phase4-results.json"))["rows"]:
        if row["group"] == "B":
            data = (
                Path("outputs/phase4/recheck") / (row["tag"] + ".json")
            ).read_bytes()
            reports[json.loads(data)["receipt"]["crop_sha256"]] = data
    items = []
    for page in loc["pages"]:
        for cand in page["candidates"]:
            crop = cand["crop"]
            key = cand["id"]
            image = (base.parent / name / (key + ".png")).read_bytes()
            assert digest(image) == crop["sha256"]
            report = reports.get(crop["sha256"])
            receipt = (
                json.loads(report)["receipt"]
                if report
                else bind(
                    sha,
                    cand["page_number"],
                    tuple(crop["pixels"]),
                    crop["sha256"],
                    "",
                    crop["status"],
                )
            )
            items.append(
                put(
                    folder,
                    key,
                    "inline" if cand["kind"] == "INLINE" else "display",
                    receipt,
                    image,
                    report,
                )
            )
    return source, dict(
        origin="combined-v2 adaptive D, stored OCR where available",
        title=name.title() + " · source excerpts",
        items=items,
        gaps=[
            "Order and placement uncertain. Check mixed lines on page.",
            "Figures, tables, paths and undetected mathematics require page review.",
        ],
    )


def sample(folder: Path, second: bool = False) -> tuple[Path, Record]:
    source = folder / ("series.pdf" if second else "algebra.pdf")
    title = "Limits and sums" if second else "Algebra practice"
    c = Canvas(str(source), pagesize=(500, 620), invariant=1)
    c.setTitle(title)
    c.setFont("Helvetica-Bold", 19)
    heading = "Reading bounds" if second else "Compare the terms"
    c.drawString(30, 570, heading)
    flow = [["heading", heading, "", ""]]
    prompts = [
        "Start with",
        "Inspect the next expression.",
        "Check the upper and lower terms.",
        "Compare these entries.",
        "Finish with the last expression.",
    ]
    refs = (
        [
            r"\sqrt{x+1}",
            r"\int_0^1 x",
            r"\sum_{i=1}^n i",
            r"\begin{matrix}1&2\\3&4\end{matrix}",
            r"\frac{1}{1+\frac{2}{x}}",
        ]
        if second
        else ["A-B", "x^2", "u_i", r"\frac{a}{b}", "p=0.4"]
    )
    raw = refs.copy()
    raw[0] = r"\sqrt{x}+1" if second else r"A\cdot B"
    specs = []

    def text(x: int, y: int, s: str, size: int = 16) -> None:
        c.setFont("Times-Roman", size)
        c.drawString(x, y, s)

    for i, prompt in enumerate(prompts):
        key = f"m{i + 1}"
        y = 510 - i * 106
        text(30, y if not i else y + 42, prompt, 13)
        if i:
            flow.append(["paragraph", prompt, "", ""])
        if second:
            if i == 0:
                text(161, y, "√", 21)
                text(176, y, "x+1")
                c.line(174, y + 16, 205, y + 16)
            elif i in (1, 2):
                text(158, y, "∫" if i == 1 else "∑", 23)
                text(169, y + 18, "1" if i == 1 else "n", 10)
                text(162, y - 14, "0" if i == 1 else "i=1", 10)
                text(190, y, "x" if i == 1 else "i")
            elif i == 3:
                for j, value in enumerate("1234"):
                    text(160 + 24 * (j % 2), y + 12 - 22 * (j // 2), value)
            else:
                text(183, y + 16, "1", 13)
                c.line(150, y + 12, 216, y + 12)
                text(155, y - 7, "1+")
                text(186, y, "2", 11)
                c.line(180, y - 2, 201, y - 2)
                text(186, y - 13, "x", 11)
        elif i == 0:
            text(160, y, "A-B")
        elif i in (1, 2):
            text(160, y, "x" if i == 1 else "u")
            text(171, y + 8 if i == 1 else y - 5, "2" if i == 1 else "i", 10)
        elif i == 3:
            text(163, y + 9, "a")
            c.line(155, y + 5, 183, y + 5)
            text(163, y - 11, "b")
        else:
            text(160, y, "p=0.4")
        suffix = f"({i})" if i else "before continuing."
        text(410 if i else 260, y, suffix, 13)
        flow.append(
            [
                "equation" if i else "paragraph",
                "" if i else prompt + " ",
                key,
                " " + suffix,
            ]
        )
        rect: Rect = (284, 2 * (620 - y - 30), 448, 2 * (620 - y + 23))
        specs.append((key, rect, raw[i], "display" if i else "inline"))
    c.save()
    items = []
    for key, rect, value, kind in specs:
        parts: list[bytes] = []

        def take(
            doc: str, crop: bytes, region: Region, dest: list[bytes] = parts
        ) -> None:
            dest.append(crop)

        capture(source, 1, rect, 0, "READY_FOR_RECOGNITION", take)
        receipt = bind(
            digest(source.read_bytes()),
            1,
            rect,
            digest(parts[0]),
            value,
            "READY_FOR_RECOGNITION",
            model="manual",
            revision="1",
        )
        items.append(put(folder, key, kind, receipt, parts[0]))
    return source, dict(
        title=title,
        items=items,
        flow=[flow],
        gaps=[],
        origin="Authored cases, simulated candidates",
    )


def build(root: Path) -> None:
    root.mkdir(parents=True)
    results: Record = {}
    for name in (
        "algebra",
        "series",
        "register",
        "lecture",
        "rational",
        "quadrature",
        "switching",
        "grid",
        "bulletin",
    ):
        folder = root / (name + "-evidence")
        folder.mkdir()
        source, index = (
            sample(folder, name == "series")
            if name in ("algebra", "series")
            else legacy(name, folder)
        )
        index.update(schema="plan-1", document=digest(source.read_bytes()))
        (folder / "index.json").write_bytes(encode(index))
        out = root / name
        prepare(source, folder, out, True)
        path = out / "manifest.json"
        d = package(path)
        mapping(path, d)
        export(path, "draft", out / "draft.html")
        if name in ("algebra", "series"):

            def act(
                k: str, s: str, cmd: str, deck: Record = d, target: Path = path
            ) -> None:
                events = history(target, deck)
                append(
                    target,
                    events[-1]["id"] if events else deck["pin"],
                    k,
                    s,
                    cmd,
                    "Simulation",
                    "Scripted demonstration",
                    "assisted",
                    METRICS,
                    f"2000-01-01T00:00:{len(events):02}+00:00",
                )

            try:
                act("m1", r"\input{dummy}", "propose")
            except ValueError as exc:
                (out / "rejected.txt").write_text("Simulated rejection. " + str(exc))
            else:
                raise AssertionError
            if name == "series":
                act("m1", d["items"]["m1"]["raw"], "unresolved")
                export(path, "draft", out / "unresolved.html")
            else:
                act("m1", "A-B", "propose")
                for key, item in d["items"].items():
                    act(key, "A-B" if key == "m1" else item["raw"], "confirm")
                export(path, "simulation", out / "simulation.html")
        try:
            export(path, "reviewed", out / "forbidden.html")
        except ValueError:
            pass
        else:
            raise AssertionError("Gate failed")
        results[name] = coverage(d, history(path, d))
        (out / "coverage.json").write_bytes(encode(results[name]))
    (root / "summary.json").write_bytes(encode(results))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
