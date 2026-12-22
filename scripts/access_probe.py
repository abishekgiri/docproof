"""Author local synthetic AT fixtures with the frozen converter."""

import sys
from pathlib import Path

from docproof.cli import publish
from docproof.review_export import shell
from docproof.review_store import preview
from docproof.source_region import require

CASES = [
    "x",
    "-3+5",
    "y^2",
    "a_i",
    r"\frac{a}{b}",
    r"\frac{1}{1+\frac{2}{x}}",
    r"\sqrt{x+1}",
    r"\sqrt[3]{x}",
    r"\int_0^1 x",
    r"\sum_{i=1}^n i",
    r"\begin{matrix}1&2\\3&4\end{matrix}",
]


def build(folder: Path) -> None:
    folder.mkdir()
    for kind in ("inline", "display"):
        parts = [
            f"<h1>Math navigation · {kind}</h1>",
            '<p class="notice">Unresolved content. Synthetic exercise.</p>',
        ]
        for n, raw in enumerate(CASES, 1):
            e = preview(raw, kind)
            require(bool(e.validation and e.xml), "Fixture conversion")
            parts.append(f"<h2>Example {n}</h2>")
            parts.append(
                f"<p>Start with {e.xml} then continue reading.</p>"
                if kind == "inline"
                else "<p>Read the next expression.</p>"
                f'<div class="math">{e.xml}</div><p>Continue reading.</p>'
            )
            parts.append(
                f'<a id="case{n}" href="#source{n}">Source for example {n}</a>'
            )
        parts.append("<h2>Authored source strings</h2>")
        for n, raw in enumerate(CASES, 1):
            parts.append(
                f'<p id="source{n}"><code>{raw.replace("&", "&amp;")}</code> '
                f'<a href="#case{n}">Return to example {n}</a></p>'
            )
        publish(
            folder / (kind + ".html"),
            shell(kind + " navigation", "".join(parts)).encode(),
        )


if __name__ == "__main__":
    build(Path(sys.argv[1]))
