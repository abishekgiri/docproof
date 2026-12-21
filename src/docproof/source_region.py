"""Receipt verification and fresh PDF observations. No evaluation data."""

import json
from collections.abc import Callable
from contextlib import closing
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from typing import Any

import pypdfium2 as pdf
import pypdfium2.raw as api
from PIL import ImageOps
from PIL.Image import Image

from .evidence import Box, Page, RenderConfig
from .extraction import encode as extraction_bytes
from .extraction import extract
from .ingestion import ingest
from .math_crops import source_box
from .math_evaluation import intersection
from .math_evidence import Evidence, convert, encode, parse
from .math_localization import Shape, shapes
from .rendering import render
from .text_models import Character

type Record = dict[str, Any]
REVISION = "1cef9f0bdcd6a4c63df7de1311fb0894593340cc"
MODEL = "breezedeus/pix2text-mfr-1.5"
type Rect = tuple[int, int, int, int]


def digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def require(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def bind(
    document: str,
    page: int,
    rect: Rect,
    crop_hash: str,
    raw: str,
    quality: str,
    border: int = 0,
    model: str = MODEL,
    revision: str = REVISION,
) -> Record:
    """For trusted producers. Pin the returned record outside candidate storage."""
    region = dict(
        document=document,
        page=page,
        index=page - 1,
        pixels=rect,
        dpi=144,
        border=border,
        quality=quality,
    )
    return dict(
        schema="region-1",
        region=region,
        region_id=digest(encode(region)),
        crop_sha256=crop_hash,
        recognition=dict(
            schema="recognition-1.0",
            region_id=digest(encode(region)),
            input_sha256=crop_hash,
            model=model,
            revision=revision,
            raw=raw,
            status="RECOGNIZED_UNVERIFIED" if raw else "MISSING",
        ),
        math_sha256=digest(encode(convert(parse(raw)).record())),
    )


@dataclass(frozen=True)
class Observation:
    native: Character
    membership: str
    symbol: str
    issues: tuple[str, ...]


@dataclass(frozen=True)
class Region:
    page: Page
    box: Box
    observations: list[Observation]
    objects: list[Shape]
    issues: list[str]
    boundary: list[str]
    outside: int
    page_warnings: list[str]
    observation_version: str = "region-1.1"


def normalize(s: str) -> str:
    return "−" if s == "-" else s


def collect(
    page: Page,
    box: Box,
    chars: list[Character],
    marks: list[Shape],
    quality: str,
    warnings: list[str],
) -> Region:
    x, y, r, t = box
    near = (x - 12, y - 18, r + 12, t + 18)
    obs: list[Observation] = []
    issues: set[str] = set()
    boundary = set() if quality == "READY_FOR_RECOGNITION" else {quality}
    seen: set[tuple[float, float]] = set()
    for c in chars:
        b = c.box
        s = c.char or "�"
        if b and not intersection(near, b):
            continue
        if not b and s.isspace():
            continue
        if len(obs) >= 256:
            raise ValueError("observation budget")
        flags = set(c.warnings)
        member = "inside"
        if s.isspace():
            member = "spacing"
        elif not b:
            member = "unlocated"
            issues.add("missing geometry")
        elif not intersection(box, b):
            member = "neighbor"
            if intersection((x - 4, y - 5, r + 4, t + 5), b) or (
                b[0] < r and b[2] > x and s in "=+−-∑∫√"
            ):
                boundary.add("nearby content")
        else:
            if min(b[0] - x, b[1] - y, r - b[2], t - b[3]) < -0.55:
                member = "partial"
                boundary.add("clipped or contaminating character")
            if (
                c.map_error is not False
                or s == "�"
                or not s.isprintable()
                or (
                    0xE000 <= ord(s) <= 0xF8FF
                    or 0xFB00 <= ord(s) <= 0xFB06
                    or ord(s) > 65535
                )
            ):
                flags.add("uncertain mapping")
            if s in ("I", "l", "O"):
                flags.add("possible letter and digit confusion")
            if c.font and "bold" in c.font.lower():
                flags.add("font meaning unresolved")
            if c.generated is not False:
                flags.add("generated or unknown")
            if c.render_mode not in (0, 1, 2):
                flags.add("nonpainting or unknown")
            if not c.size or c.size <= 0 or not c.origin or not c.font:
                flags.add("missing metrics")
            if c.angle_radians is None or abs(c.angle_radians) > 0.01:
                flags.add("rotated glyph")
            if c.origin:
                key = tuple(round(v, 2) for v in c.origin)
                point = (key[0], key[1])
                if point in seen:
                    flags.add("duplicate origin")
                seen.add(point)
            issues.update(flags)
        obs.append(Observation(c, member, normalize(s), tuple(sorted(flags))))
    objects = [o for o in marks if not o.box or intersection(near, o.box)]
    require(len(objects) <= 64, "object budget")
    for o in objects:
        if not o.box:
            issues.add("unknown object bounds")
        elif intersection(box, o.box):
            if o.kind == "coincident_text":
                issues.add("coincident text object bounds")
            if o.kind == "image":
                issues.add("image overlap")
            a, bottom, end, top = o.box
            if min(a - x, bottom - y, r - end, t - top) < -0.55:
                boundary.add("partial object")
        elif intersection((x - 4, y - 4, r + 4, t + 4), o.box):
            boundary.add("nearby object")
    if page.rotation_clockwise:
        issues.add("rotated page")
    if "ambiguous_objects_or_nonpainting_text" in warnings:
        issues.add("page ambiguity")
    return Region(
        page,
        box,
        obs,
        objects,
        sorted(issues),
        sorted(boundary),
        len(chars) - len(obs),
        warnings,
    )


def crop_bytes(image: Image, rect: Rect, border: int) -> bytes:
    part = image.crop(rect)
    if border:
        part = ImageOps.expand(part.convert("RGB"), border, fill="white")
    with BytesIO() as buf:
        part.save(buf, "PNG", dpi=(144, 144))
        return buf.getvalue()


def capture(
    path: Path,
    page: int,
    rect: Rect,
    border: int,
    quality: str,
    consume: Callable[[str, bytes, Region], None],
) -> None:
    with ingest(path) as (doc, info):
        text, _ = extract(doc, info, page)
        extraction_bytes(text)
        p = text.pages[0]
        with closing(doc[page - 1]) as pg:
            marks = shapes(pg)
            # PDFium can suppress repeated glyphs in the text page. Check
            # independently enumerated text objects before accepting a run.
            seen: set[Box] = set()
            for i, obj in enumerate(pg.get_objects(max_depth=1)):
                require(i < 5000, "object budget")
                if obj.type != api.FPDF_PAGEOBJ_TEXT:
                    continue
                try:
                    bounds = obj.get_bounds()
                except pdf.PdfiumError:
                    marks.append(Shape(i, "unlocated_text", None))
                    continue
                if bounds in seen:
                    marks.append(Shape(i, "coincident_text", bounds))
                seen.add(bounds)

        def observe(image: Image, mapping: pdf.PdfPosConv) -> None:
            x, y, r, b = rect
            require(
                0 <= x < r <= image.width and 0 <= y < b <= image.height,
                "region outside page",
            )
            w, h = r - x + 2 * border, b - y + 2 * border
            require(max(w, h) <= 4096 and w * h <= 2_000_000, "crop budget")
            data = crop_bytes(image, rect, border)
            require(len(data) <= 4_000_000, "crop bytes")
            region = collect(
                p.page,
                source_box(mapping, rect),
                p.characters,
                marks,
                quality,
                p.warnings,
            )
            consume(info.sha256, data, region)

        render(doc, info, page, RenderConfig(), annotate=observe)


def inspect_record(data: bytes, pin: str) -> tuple[Record, Evidence]:
    require(len(data) <= 131072 and digest(data) == pin, "receipt digest")
    d: Record = json.loads(data)
    region = d["region"]
    pred = d["recognition"]
    raw = pred["raw"]
    require(isinstance(raw, str) and len(raw) <= 4096, "prediction limit")
    require(
        (pred["model"], pred["revision"]) in ((MODEL, REVISION), ("manual", "1")),
        "model",
    )
    require(
        region["quality"]
        in {
            "READY_FOR_RECOGNITION",
            "AMBIGUOUS_BOUNDARY",
            "POSSIBLE_CONTAMINATION",
            "POSSIBLE_TRUNCATION",
            "MASKED",
            "MISSING",
        },
        "quality",
    )
    require(
        type(region["page"]) is int and region["border"] in (0, 4), "page or border"
    )
    rect = region["pixels"]
    require(len(rect) == 4 and all(type(v) is int for v in rect), "coordinates")
    expected = bind(
        region["document"],
        region["page"],
        rect,
        d["crop_sha256"],
        raw,
        region["quality"],
        region["border"],
        pred["model"],
        pred["revision"],
    )
    require(encode(expected) == data, "inconsistent evidence")
    return d, convert(parse(raw))
