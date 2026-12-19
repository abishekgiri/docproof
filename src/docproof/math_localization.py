"""Line baseline and source-based candidate proposals."""

import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from math import isfinite

import pypdfium2 as pdf
import pypdfium2.raw as api

from .evidence import Box, ProcessingError
from .layout import bounds
from .math_evaluation import iou
from .math_features import RULES, signals, terms
from .text_models import PageText, Region


@dataclass
class Candidate:
    id: str
    sha256: str
    page_index: int
    page_number: int
    box: Box
    indices: list[int]
    objects: list[int]
    lines: list[str]
    context: str
    kind: str
    features: dict[str, float | bool | None]
    terms: dict[str, int]
    threshold: int
    score: int
    provenance: list[str]
    warnings: list[str]
    algorithm: str
    config_version: str = "1.0"
    crop: dict[str, object] = field(default_factory=dict)


def baseline(p: PageText, digest: str) -> list[Candidate]:
    out: list[Candidate] = []
    for line in p.lines:
        if any(c in "=+−<>≥≤" for c in line.text):
            out.append(
                Candidate(
                    f"p{p.page.number}-c{len(out) + 1}",
                    digest,
                    p.page.index,
                    p.page.number,
                    line.box,
                    line.indices,
                    [],
                    [line.id],
                    line.text,
                    "DISPLAY",
                    {"operator": True},
                    {"operator": 1},
                    1,
                    1,
                    ["whole operator line"],
                    line.warnings,
                    "baseline-v1",
                )
            )
    if len(out) > 100:
        raise ProcessingError("candidates", "Page candidate limit exceeded.")
    return out


@dataclass(frozen=True)
class Shape:
    index: int
    kind: str
    box: Box | None


def shapes(page: pdf.PdfPage) -> list[Shape]:
    out = []
    for i, obj in enumerate(page.get_objects(max_depth=1)):
        if obj.type not in (api.FPDF_PAGEOBJ_PATH, api.FPDF_PAGEOBJ_IMAGE):
            continue
        try:
            b = obj.get_bounds()
            box = b if all(map(isfinite, b)) else None
        except pdf.PdfiumError:
            box = None
        out.append(
            Shape(i, "image" if obj.type == api.FPDF_PAGEOBJ_IMAGE else "path", box)
        )
    return out


def spans(line: Region, p: PageText) -> Iterator[list[int]]:
    """Use one placeholder per native index, never index the range text."""
    s = "".join(p.characters[i].char or "�" for i in line.indices)
    stop = list(re.finditer(r"[A-Za-z]{2,}|[,;:?]|\.(?!\d)|\$|%", s))
    depth = 0
    inner = set()
    for offset, ch in enumerate(s):
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth = max(0, depth - 1)
        elif ch == "," and depth:
            inner.add(offset)
    left = 0
    for token in [*stop, None]:
        if token and token.start() in inner:
            continue
        if token and (
            token.group() in RULES.functions.split()
            or len(token.group()) <= 4
            and len(
                {
                    p.characters[i].size
                    for i in line.indices[token.start() : token.end()]
                }
            )
            > 1
            or len(token.group()) == 2
            and token.group().isalpha()
            and token.group().lower()
            not in ("is", "in", "of", "to", "we", "if", "or", "at")
        ):
            continue
        end = token.start() if token else len(s)
        value = s[left:end].strip()
        value = re.sub(r"\s+\(\d+\)$", "", value)
        if value:
            start = s.index(value, left, end)
            yield line.indices[start : start + len(value)]
        if token:
            left = token.end()


def spatial(
    p: PageText, objects: list[Shape]
) -> Iterator[tuple[list[Region], list[Shape], str]]:
    """Bounded search across line/block boundaries in original canvas space."""
    bars = []
    for obj in objects:
        if obj.kind != "path" or not obj.box:
            continue
        x, y, r, t = obj.box
        if not (8 <= r - x <= 180 and 0 < t - y <= 3):
            continue
        nearby = [
            line
            for line in p.lines
            if x - 2 <= line.box[0]
            and line.box[2] <= r + 2
            and abs((line.box[1] + line.box[3] - y - t) / 2) < 22
        ]
        above = [a for a in nearby if a.box[1] >= y]
        below = [a for a in nearby if a.box[3] <= t]
        if above and below:
            bars.append(
                (
                    [
                        min(above, key=lambda a: a.box[1]),
                        max(below, key=lambda a: a.box[3]),
                    ],
                    [obj],
                )
            )
    for i, (rows, marks) in enumerate(bars):
        if not rows:
            continue
        for more, other in bars[i + 1 :]:
            if any(a in rows for a in more):
                rows.extend(a for a in more if a not in rows)
                marks.extend(other)
                more.clear()
        yield rows, marks, "horizontal path straddled by aligned rows"
    for i, line in enumerate(p.lines):
        s = line.text.strip()
        x, y, r, t = line.box
        if any(c in s for c in "∫∏∑"):
            linked = [
                a
                for a in p.lines[max(0, i - 5) : i + 6]
                if x - 8 <= a.box[0] <= r + 35
                and abs((a.box[1] + a.box[3] - y - t) / 2) < 30
            ]
            yield linked, [], "large operator neighborhood"
        if i + 1 < len(p.lines):
            nxt = p.lines[i + 1]
            if (
                abs(nxt.box[0] - x) < 25
                and 0 < y - nxt.box[3] < 16
                and (
                    (s.startswith(("[", "{")) and nxt.text.strip().startswith(s[0]))
                    or ("=" in s and nxt.text.strip().startswith("="))
                )
            ):
                yield [line, nxt], [], "aligned continuation or bracket rows"


def deduplicate(proposals: list[Candidate]) -> list[Candidate]:
    kept: list[Candidate] = []
    for item in sorted(proposals, key=lambda a: -a.score):
        for earlier in kept:
            if iou(earlier.box, item.box) >= RULES.duplicate_iou or (
                earlier.objects and set(item.indices) <= set(earlier.indices)
            ):
                earlier.provenance.append(f"suppressed {item.id} overlap {item.box}")
                break
        else:
            kept.append(item)
    return sorted(kept, key=lambda a: (-a.box[3], a.box[0]))


def detect(
    p: PageText, digest: str, objects: list[Shape], mode: str
) -> list[Candidate]:
    if mode == "baseline":
        return baseline(p, digest)
    if len(p.lines) > 500 or len(objects) > 500:
        raise ProcessingError("geometry", "Too many lines or objects for grouping.")
    geometry = mode in ("combined", "spatial")
    typography = mode in ("combined", "typography")
    proposals: list[Candidate] = []
    consumed: set[int] = set()

    def add(
        rows: list[Region], refs: list[int], marks: list[Shape], reason: str
    ) -> None:
        chars = [p.characters[i] for i in refs]
        boxes = [c.box for c in chars if c.box] + [m.box for m in marks if m.box]
        if not boxes:
            return
        box = bounds(boxes)
        text = "".join(c.char or "�" for c in chars).strip()
        context = "\n".join(a.text for a in rows)
        f = signals(chars)
        f["single"] = len(text) == 1 and text.isalpha()
        f["context"] = bool(
            re.search(r"\b(let|where|given|assume|variable|evaluate)\b", context, re.I)
        )
        f["path"] = bool(marks)
        f["multiline"] = len(rows) > 1
        f["center_offset"] = abs(
            (box[0] + box[2] - p.page.visible_box[0] - p.page.visible_box[2]) / 2
        )
        if geometry and f["single"] and chars[0].origin and chars[0].size:
            y = chars[0].origin[1]
            size = chars[0].size
            box = (
                box[0],
                min(box[1], y - size * 0.12),
                box[2],
                max(box[3], y + size * 0.72),
            )
        parts = terms(f, typography, geometry)
        if reason:
            parts[reason] = 7
        score = sum(parts.values())
        if (
            score < RULES.threshold
            or not text
            or (not reason and len(text) == 1 and not f["context"])
        ):
            return
        prose = bool(re.search(r"[A-Za-z]{3,}", context.replace(text, "", 1)))
        adjacent = any(
            abs(a.box[1] - box[1]) < 4
            and a.id != rows[0].id
            and a.text.strip().lower() in ("and", "or", "here.")
            for a in p.lines
        )
        kind = "DISPLAY" if reason or not (prose or adjacent) else "INLINE"
        warnings = sorted({w for c in chars for w in c.warnings if w != "no_ink_box"})
        if warnings or (f["single"] and not f["italic"]):
            kind = "UNCERTAIN"
            warnings.append("review boundary")
        if len(proposals) >= 100:
            raise ProcessingError("candidates", "Page proposal limit exceeded.")
        proposals.append(
            Candidate(
                f"p{p.page.number}-c{len(proposals) + 1}",
                digest,
                p.page.index,
                p.page.number,
                box,
                refs,
                [m.index for m in marks],
                [a.id for a in rows],
                context,
                kind,
                f,
                parts,
                RULES.threshold,
                score,
                [reason or "bounded token span"],
                warnings,
                mode + "-v1",
            )
        )

    if geometry:
        for rows, marks, reason in spatial(p, objects):
            refs = [j for a in rows for j in a.indices]
            add(rows, refs, marks, reason)
            consumed.update(refs)
    for line in p.lines:
        if len(line.indices) > 512:
            raise ProcessingError("geometry", "Line exceeds 512 records.")
        if not consumed.intersection(line.indices):
            for span in spans(line, p):
                add([line], span, [], "")
    return deduplicate(proposals)
