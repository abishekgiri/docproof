"""Second-pass proposals. Never change the native character stream."""

import re
from dataclasses import replace

from .evidence import ProcessingError
from .layout import bounds
from .math_evaluation import area, intersection
from .math_localization import Candidate, Shape, detect, spans
from .text_models import PageText, Region


def refine(
    page: PageText, digest: str, marks: list[Shape]
) -> tuple[list[Candidate], list[Candidate]]:
    original = detect(page, digest, marks, "combined")
    chars = page.characters
    items = []
    for item in original:
        c = replace(
            item,
            algorithm="combined-v2",
            config_version="2.1",
            provenance=item.provenance.copy(),
            warnings=item.warnings.copy(),
        )
        value = "".join(chars[i].char or "?" for i in c.indices).strip()
        if re.fullmatch(r"[A-Z]{1,4}\s*-\s*[A-Z0-9]{1,5}", value):
            named = re.search(
                r"\b(rooms?|gates?|sections?|floors?|pages?|courses?|labs?|buildings?)\s+"
                + re.escape(value)
                + r"\b",
                c.context,
                re.I,
            )
            if (
                named
                and not any(
                    c.features.get(f)
                    for f in ("italic", "math_font", "relation", "context")
                )
                and not re.search(r"[=<>+−]", c.context)
            ):
                continue
            c.warnings.append("identifier or subtraction")
        if re.search(r"\S\(\d+\)$", value) and "=" in value:
            c.warnings.append("possible attached equation number or argument")
        if c.features.get("single"):
            ink = [chars[i].box for i in c.indices if chars[i].box is not None]
            if ink:
                c.box = bounds([b for b in ink if b])
                c.provenance.append("single glyph ink without nominal floor")
        items.append(c)

    # A short inner rule can sit just beyond a v1 fraction. Require an
    # operand flush against each face before extending the envelope.
    for c in items:
        if not c.objects:
            continue
        x, y, r, t = c.box
        linked = set(c.lines)
        for m in marks:
            if m.kind != "path" or not m.box:
                continue
            left, bottom, right, top = m.box
            if not (
                x <= left < right <= r
                and 0 < top - bottom <= 3
                and y - 2 <= bottom <= t + 2
            ):
                continue
            if right - left < 8:
                faces = [
                    a
                    for a in page.lines
                    if left - 1 <= a.box[0]
                    and a.box[2] <= right + 1
                    and (0 <= a.box[1] - top <= 3 or 0 <= bottom - a.box[3] <= 3)
                ]
                if len(faces) == 2 and linked.intersection(a.id for a in faces):
                    linked.update(a.id for a in faces)
            elif bottom < y or top > t:
                continue
            if m.index not in c.objects and y <= bottom and top <= t:
                c.objects = [*c.objects, m.index]
        linked.update(
            a.id
            for a in page.lines
            if intersection(a.box, c.box) >= 0.95 * area(a.box) and area(a.box) > 0
        )
        if linked != set(c.lines):
            connected = [a for a in page.lines if a.id in linked]
            c.lines = [a.id for a in connected]
            c.indices = [i for a in connected for i in a.indices]
            c.context = "\n".join(a.text for a in connected)
            c.box = bounds([c.box] + [a.box for a in connected])
            c.provenance.append("contained row or linked short fraction rule")
            c.warnings.append("inferred fraction membership")
    claimed = [set(a.indices) for a in items if a.objects]
    items = [
        a
        for a in items
        if a.objects or not any(s.issuperset(a.indices) for s in claimed)
    ]
    seen = {i for c in items for i in c.indices}

    def propose(rows: list[Region], ids: list[int], reason: str) -> None:
        if len(items) >= 100 or len(ids) > 2048:
            raise ProcessingError("candidates", "Refinement budget exceeded.")
        box = bounds([b for i in ids if (b := chars[i].box)])
        paths = [
            m
            for m in marks
            if m.kind == "path"
            and m.box
            and box[0] - 2 <= m.box[0] < m.box[2] <= box[2] + 2
            and box[1] <= m.box[1] <= m.box[3] <= box[3]
            and m.box[3] - m.box[1] <= 3
        ]
        items.append(
            Candidate(
                "",
                digest,
                page.page.index,
                page.page.number,
                bounds([box] + [m.box for m in paths if m.box]),
                ids,
                [m.index for m in paths],
                [r.id for r in rows],
                "\n".join(r.text for r in rows),
                "INLINE" if len(ids) == 1 else "DISPLAY",
                {"math_font": True},
                {reason: 3},
                3,
                3,
                [reason],
                ["inferred font grouping"],
                "combined-v2",
                "2.1",
            )
        )

    grouped: set[int] = set()
    for line in page.lines:
        if re.search(r"\b(let|given|assume|where|variable)\b", line.text, re.I):
            for span in spans(line, page):
                if len(span) == 1 and span[0] not in seen:
                    ch = chars[span[0]]
                    if (
                        (ch.font or "").startswith("CMMI")
                        and (ch.char or "").isalpha()
                        and ch.box
                    ):
                        propose([line], span, "contextual math italic")
        anchors = [
            i
            for i in line.indices
            if (chars[i].font or "").startswith("CMEX")
            and (b := chars[i].box)
            and b[3] - b[1] >= 12
        ]
        if not anchors or grouped.intersection(line.indices):
            continue
        x, y, r, t = line.box
        # Keep a fixed vertical band. Only grow horizontally for aligned rows.
        rows = [line]
        for _ in range(3):
            rows = [
                a
                for a in page.lines
                if y - 6 <= (a.box[1] + a.box[3]) / 2 <= t + 6
                and a.box[0] <= r + 12
                and a.box[2] >= x - 12
                and a.box[2] - a.box[0] < 180
            ]
            if not rows:
                break
            x, _, r, _ = bounds([a.box for a in rows])
        ids = [i for a in rows for i in a.indices]
        selected = set(ids)
        if len(rows) < 2 or not selected.issuperset(anchors) or grouped & selected:
            continue
        if any(re.search(r"[A-Za-z]{5,}", a.text) for a in rows):
            continue
        # Only subsume whole proposals, retaining original IDs in the audit.
        items = [a for a in items if not selected.issuperset(a.indices)]
        propose(rows, ids, "tall extension font with aligned rows")
        grouped.update(ids)
    for j, c in enumerate(sorted(items, key=lambda a: (-a.box[3], a.box[0])), 1):
        c.id = f"p{page.page.number}-c{j}"
    return sorted(items, key=lambda a: (-a.box[3], a.box[0])), original
