"""Small output-only Presentation MathML profile."""

import re
from dataclasses import dataclass
from xml.etree import ElementTree as ET

from .notation import DEFAULT, Failure, Issue, Limits, Node

NS = "http://www.w3.org/1998/Math/MathML"
LEAVES = {"mi", "mo", "mn", "mtext"}
ARITY = {
    "msqrt": 1,
    "math": 1,
    "mtd": 1,
    "msup": 2,
    "msub": 2,
    "mfrac": 2,
    "mroot": 2,
    "munder": 2,
    "mover": 2,
    "munderover": 3,
    "msubsup": 3,
}
CONTAINERS = {"mrow", "mtable", "mtr"}


@dataclass(frozen=True)
class Validation:
    elements: int
    depth: int
    size: int
    matched: bool
    profile: str = "presentation-1"


def element(tag: str, *children: ET.Element, text: str | None = None) -> ET.Element:
    e = ET.Element(tag)
    e.text = text
    e.extend(children)
    return e


def layout(n: Node, block: bool) -> ET.Element:
    kind = n.kind
    parts = [layout(c, block) for c in n.children]
    if kind == "sequence":
        return element("mrow", *parts)
    if kind == "group":
        return parts[0]
    if kind == "frac":
        return element("mfrac", *parts)
    if kind == "sqrt":
        return element("mroot" if len(parts) == 2 else "msqrt", *parts)
    if kind == "scripts":
        stacked = block and n.children[0].value in ("∑", "∏")
        sub = n.children[1].role == "subscript"
        tags = (
            ("munderover", "munder", "mover")
            if stacked
            else ("msubsup", "msub", "msup")
        )
        return element(tags[0 if len(parts) == 3 else 1 if sub else 2], *parts)
    if kind == "overline":
        return element("mover", parts[0], element("mo", text="¯"))
    if kind == "mathrm":
        parts[0][0].set("mathvariant", "normal")
        return parts[0]
    if kind == "row":
        return element("mtr", *(element("mtd", c) for c in parts))
    if kind in ("table", "fenced"):
        inner = element("mtable", *parts) if kind == "table" else parts[0]
        fence = (
            {"pmatrix": "()", "bmatrix": "[]", "cases": "{"}.get(n.value, "")
            if kind == "table"
            else n.value
        )
        if not fence:
            return inner
        row = element("mrow", element("mo", text=fence[0]), inner)
        if len(fence) == 2:
            row.append(element("mo", text=fence[1]))
        return row
    tag = {
        "identifier": "mi",
        "function": "mi",
        "operatorname": "mi",
        "operator": "mo",
        "large": "mo",
        "number": "mn",
        "prime": "mo",
        "text": "mtext",
        "textrm": "mtext",
    }.get(kind)
    if not tag:
        raise Failure(
            Issue("CONVERSION_FAILED", "Unknown notation", n.start, kind, n.role)
        )
    return element(tag, text=n.value)


def serialize(n: Node, block: bool = False) -> str:
    root = element("math", layout(n, block))
    root.set("xmlns", NS)
    root.set("display", "block" if block else "inline")
    return ET.tostring(root, encoding="unicode")


def validate(
    xml: str, n: Node, block: bool = False, limits: Limits = DEFAULT
) -> Validation:
    """Check only our own serialized form against the supplied notation."""

    def error(message: str, path: str = "math") -> Failure:
        return Failure(Issue("OUTPUT_VALIDATION_FAILED", message, 0, "", path))

    if (
        len(xml) > limits.output
        or "<!" in xml
        or "<?" in xml
        or len(re.findall(r"\sxmlns(?=[:=\s])", xml)) != 1
    ):
        raise error("Size or prohibited declaration")
    try:
        size = len(xml.encode())
        if size > limits.output:
            raise error("Byte limit")
        root = ET.fromstring(xml)
    except (ET.ParseError, UnicodeError) as exc:
        raise error("Invalid XML") from exc
    expected = element("math", layout(n, block))
    expected.set("display", "block" if block else "inline")
    stack = [(root, expected, 1, "math")]
    count = peak = 0
    while stack:
        actual, target, depth, path = stack.pop()
        count += 1
        peak = max(depth, peak)
        if count > limits.elements or depth > limits.xml_depth:
            raise error("XML limit", path)
        tag = target.tag
        if (
            actual.tag != f"{{{NS}}}{tag}"
            or tag not in LEAVES | CONTAINERS | ARITY.keys()
        ):
            raise error(f"Expected {tag} in MathML namespace", path)
        if actual.attrib != target.attrib or actual.tail or actual.text != target.text:
            raise error("Attribute, token or order change", path)
        if len(actual) != len(target) or len(actual) != ARITY.get(
            tag, 0 if tag in LEAVES else len(actual)
        ):
            raise error("Missing or extra child", path)
        for i, (a, b) in enumerate(zip(actual, target, strict=True)):
            stack.append((a, b, depth + 1, f"{path}/{b.tag}[{i}]"))
    return Validation(count, peak, size, True)
