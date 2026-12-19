"""Text schema 1.1. Nested character indices are local to the enclosing page."""

from dataclasses import dataclass

from .evidence import Box, Document, Page, Rendered


@dataclass(frozen=True)
class Character:
    index: int
    text_index: int | None
    unicode_value: int | None
    char: str | None
    box: Box | None
    origin: tuple[float, float] | None
    font: str | None
    size: float | None
    angle_radians: float | None
    generated: bool | None
    map_error: bool | None
    render_mode: int | None
    warnings: tuple[str, ...]


@dataclass(frozen=True)
class Region:
    id: str
    page_number: int
    box: Box
    indices: list[int]
    text: str
    method: str
    warnings: list[str]
    line_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class Content:
    classification: str
    records: int
    usable_nonspace: int
    text_objects: int
    images: int
    vectors: int
    other_objects: int
    text_box_area_ratio: float
    image_box_area_ratio: float


@dataclass(frozen=True)
class PageText:
    page: Page
    raw_text: str
    bounded_text: str
    characters: list[Character]
    lines: list[Region]
    blocks: list[Region]
    extraction_order: list[str]
    inferred_order: list[str]
    content: Content
    warnings: list[str]


@dataclass(frozen=True)
class Extraction:
    document: Document
    pages: list[PageText]
    docproof_version: str
    overlay: Rendered | None
    method: str = "PdfTextPage.get_text_range / get_text_bounded (surrogatepass)"
    schema_version: str = "1.1"
