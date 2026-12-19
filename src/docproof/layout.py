"""Heuristics in original PDF coordinates for simple horizontal LTR text."""

from dataclasses import dataclass
from itertools import groupby

from .evidence import Box, Page, ProcessingError
from .text_models import Character, Region


@dataclass(frozen=True)
class Policy:
    baseline_em: float = 0.48
    gap_em: float = 1.6
    block_gap_em: float = 0.95


DEFAULT = Policy()


def bounds(boxes: list[Box]) -> Box:
    return (
        min(b[0] for b in boxes),
        min(b[1] for b in boxes),
        max(b[2] for b in boxes),
        max(b[3] for b in boxes),
    )


def lines_for(
    page: Page, chars: list[Character], warnings: list[str], policy: Policy = DEFAULT
) -> list[Region]:
    # Keep unplaced characters in raw evidence, never synthesize their geometry.
    items = []
    for c in chars:
        if not c.box or c.generated or c.render_mode in (3, 7):
            continue
        if c.angle_radians is None or abs(c.angle_radians) > 0.02:
            if "unsupported_orientation" not in warnings:
                warnings.append("unsupported_orientation")
            continue
        baseline = c.origin[1] if c.origin else c.box[1]
        items.append(
            (baseline, c.box[0], c.index, c.size or c.box[3] - c.box[1], c.box)
        )
    items.sort(key=lambda v: -v[0])
    rows: list[list[tuple[float, float, int, float, Box]]] = []
    anchor = None
    for item in items:
        # Use the largest type on this row as the baseline anchor.
        if anchor is None or anchor[0] - item[0] > policy.baseline_em * max(
            anchor[3], item[3]
        ):
            anchor = item
            rows.append([])
        if item[3] > anchor[3]:
            anchor = item
        rows[-1].append(item)
    lines: list[Region] = []
    for row in rows:
        row.sort(key=lambda v: v[1])
        spans: list[list[int]] = []
        end = 0.0
        for _, x, i, size, box in row:
            if not spans or x - end > policy.gap_em * size:
                spans.append([])
                end = box[2]
            spans[-1].append(i)
            end = max(end, box[2])
        for indices in spans:
            # Retain PDFium spaces between neighbors even without a usable box.
            refs: list[int] = []
            for i in indices:
                if refs and i == refs[-1] + 2 and chars[i - 1].char == " ":
                    refs.append(i - 1)
                refs.append(i)
            units = "".join(chr(chars[i].unicode_value or 0xFFFD) for i in refs)
            value = units.encode("utf-16-le", "surrogatepass").decode(
                "utf-16-le", "replace"
            )
            if not value.strip():
                continue
            boxes = [b for i in indices if (b := chars[i].box)]
            issues = sorted({w for i in refs for w in chars[i].warnings})
            lines.append(
                Region(
                    f"p{page.number}-l{len(lines) + 1}",
                    page.number,
                    bounds(boxes),
                    refs,
                    value,
                    "baseline-gap-v1",
                    issues,
                )
            )
    return lines


def blocks_for(
    page: Page, lines: list[Region], warnings: list[str], policy: Policy = DEFAULT
) -> list[Region]:
    left, bottom, right, top_edge = page.visible_box
    mid = (left + right) / 2

    def side(line: Region) -> int:
        margin = (top_edge - bottom) * 0.10
        if line.box[1] < bottom + margin or line.box[1] > top_edge - margin:
            return 2
        return 0 if line.box[2] < mid else 1 if line.box[0] > mid else 2

    lefts = [r for r in lines if side(r) == 0]
    rights = [r for r in lines if side(r) == 1]
    columns = (
        len(lefts) >= 2
        and len(rights) >= 2
        and (
            max(r.box[3] for r in rights) > min(r.box[1] for r in lefts)
            and max(r.box[3] for r in lefts) > min(r.box[1] for r in rights)
        )
    )
    if columns:
        warnings.append("two_columns_inferred")
    elif lefts and rights:
        warnings.append("ambiguous_columns")
    if page.rotation_clockwise:
        warnings.append("order_in_unrotated_space")
    ordered = sorted(lines, key=lambda r: (-r.box[3], r.box[0]))
    groups: list[list[Region]] = []
    for spanning, band in groupby(ordered, lambda r: columns and side(r) == 2):
        batch = list(band)
        if columns and not spanning:
            batch.sort(key=side)
        prev = None
        for line in batch:
            x, _, _, top = line.box
            height = top - line.box[1]
            if (
                prev is None
                or (columns and side(prev) != side(line))
                or abs(prev.box[0] - x) > height
                or prev.box[1] - top > policy.block_gap_em * height
            ):
                groups.append([])
            groups[-1].append(line)
            prev = line
    if len(groups) > 500:
        raise ProcessingError("blocks", "More than 500 blocks on one page.")
    return [
        Region(
            f"p{page.number}-b{i}",
            page.number,
            bounds([r.box for r in group]),
            [j for r in group for j in r.indices],
            "\n".join(r.text for r in group),
            "column-gap-v1",
            sorted({w for r in group for w in r.warnings}),
            tuple(r.id for r in group),
        )
        for i, group in enumerate(groups, 1)
    ]
