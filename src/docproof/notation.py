"""Bounded notation grammar. Never execute the supplied notation."""

import re
from dataclasses import dataclass, fields, replace
from typing import NoReturn


@dataclass(frozen=True)
class Limits:
    length: int = 4096
    tokens: int = 1024
    depth: int = 24
    dimension: int = 12
    output: int = 65536
    xml_depth: int = 96
    elements: int = 4096

    def __post_init__(self) -> None:
        for f in fields(self):
            if not 1 <= getattr(self, f.name) <= f.default:
                raise ValueError("Invalid processing limit")


DEFAULT = Limits()


@dataclass(frozen=True)
class Issue:
    category: str
    message: str
    position: int
    token: str
    context: str


class Failure(ValueError):
    def __init__(self, issue: Issue):
        self.issue = issue
        super().__init__(issue.message)


@dataclass(frozen=True)
class Token:
    raw: str
    kind: str
    start: int
    end: int
    value: str
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True)
class Node:
    kind: str
    value: str
    start: int
    end: int
    children: tuple["Node", ...] = ()
    role: str = "item"
    warnings: tuple[str, ...] = ()
    schema: str = "notation-1"

    @property
    def identifier(self) -> str:
        return f"{self.kind}@{self.start}-{self.end}"

    def record(self) -> dict[str, object]:
        return {
            **vars(self),
            "id": self.identifier,
            "children": [c.record() for c in self.children],
        }


names = (
    "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi "
    "omicron pi rho sigma tau upsilon phi chi psi omega Gamma Delta Theta Lambda "
    "Xi Pi Sigma Upsilon Phi Psi Omega"
)
greek = dict(zip(names.split(), "αβγδεζηθικλμνξοπρστυφχψωΓΔΘΛΞΠΣΥΦΨΩ", strict=True))
symbols = {**greek, "infty": "∞"}
operators = dict(
    le="≤",
    leq="≤",
    ge="≥",
    geq="≥",
    ne="≠",
    neq="≠",
    times="×",
    div="÷",
    cdot="·",
    pm="±",
)
large = {"int": "∫", "sum": "∑", "prod": "∏"}
functions = {"cos", "sin", "tan", "log", "ln", "exp"}
formats = {"mathrm", "text", "textrm", "overline", "operatorname"}
commands = {"frac", "sqrt", "left", "right"} | functions | large.keys()
markers = {
    "{": "open",
    "}": "close",
    "^": "sup",
    "_": "sub",
    "'": "prime",
    "&": "column",
    r"\\": "row",
    r"\,": "spacing",
    ".": "point",
    ",": "punctuation",
}
lexeme = re.compile(r"\\(?:[a-zA-Z]+|[\s\S])?|[ \t\r\n]+|[\s\S]")


def classify(raw: str) -> tuple[str, str]:
    if raw in markers:
        return markers[raw], raw
    if raw[0] in " \t\r\n":
        return "space", raw
    if raw in "()[]|":
        return "delimiter", raw
    if raw in "+-−*/=<>≤≥≠×÷·±":
        return "operator", "−" if raw == "-" else raw
    if raw.isascii() and raw.isdigit():
        return "number", raw
    if (raw.isascii() and raw.isalpha()) or raw in symbols.values():
        return "identifier", raw
    if raw.startswith("\\"):
        name = raw[1:]
        if name in symbols:
            return "identifier", symbols[name]
        if name in operators:
            return "operator", operators[name]
        if name in formats:
            return "format", name
        if name in ("begin", "end"):
            return "environment", name
        if name in commands:
            return "command", large.get(name, name)
    return "unknown", raw


def tokenize(raw: str, limits: Limits = DEFAULT) -> tuple[Token, ...]:
    if len(raw) > limits.length:
        raise Failure(
            Issue("RESOURCE_LIMIT_EXCEEDED", "Input length", limits.length, "", "lexer")
        )
    result: list[Token] = []
    for m in lexeme.finditer(raw):
        if len(result) >= limits.tokens:
            raise Failure(
                Issue(
                    "RESOURCE_LIMIT_EXCEEDED", "Token count", m.start(), m[0], "lexer"
                )
            )
        kind, value = classify(m[0])
        warnings = ("Unsupported token",) if kind == "unknown" else ()
        result.append(Token(m[0], kind, *m.span(), value, warnings))
    return tuple(result)


class Parser:
    def __init__(self, raw: str, tokens: tuple[Token, ...], limits: Limits = DEFAULT):
        self.raw = raw
        self.limits = limits
        self.tokens = [t for t in tokens if t.kind not in ("space", "spacing")]
        self.tokens.append(Token("", "eof", len(raw), len(raw), ""))
        self.i = 0
        self.in_table = False

    @property
    def current(self) -> Token:
        return self.tokens[self.i]

    def fail(
        self,
        message: str,
        category: str = "MALFORMED_INPUT",
        context: str = "expression",
    ) -> NoReturn:
        t = self.current
        raise Failure(Issue(category, message, t.start, t.raw, context))

    def take(self, value: str | None = None) -> Token:
        t = self.current
        if not t.raw or (value is not None and t.value != value):
            self.fail(f"Expected {value or 'argument'}")
        self.i += 1
        return t

    def check(self, depth: int) -> None:
        if depth > self.limits.depth:
            self.fail("Nesting depth", "RESOURCE_LIMIT_EXCEEDED")

    def parse(self) -> Node:
        for i, t in enumerate(self.tokens):
            if t.kind == "unknown":
                self.i = i
                self.fail(
                    "Outside allowlist",
                    "UNSUPPORTED_COMMAND"
                    if t.raw.startswith("\\")
                    else "UNSUPPORTED_STRUCTURE",
                    "lexer",
                )
        root = self.sequence(0, {""})
        if self.current.raw:
            self.fail("Trailing material")
        return replace(root, role="root")

    def sequence(
        self, d: int, stop: set[str], align: bool = False, empty: bool = False
    ) -> Node:
        self.check(d)
        start = self.current.start
        items: list[Node] = []
        need = True
        while self.current.value not in stop:
            t = self.current
            if not t.raw:
                self.fail("Unclosed expression")
            if (
                (align or empty)
                and t.value == "{"
                and self.tokens[self.i + 1].value == "}"
                and not items
            ):
                self.take()
                self.take()
                continue
            if t.kind == "operator":
                if (
                    need
                    and t.value not in ("+", "−", "±")
                    and not (align and not items and t.value in "=<>≤≥≠")
                ):
                    self.fail("Missing left operand")
                self.take()
                items.append(Node("operator", t.value, t.start, t.end))
                need = True
                continue
            base = self.atom(d, align and not items)
            scripts: dict[str, Node] = {}
            while self.current.kind in ("sub", "sup", "prime"):
                marker = self.current
                role = "subscript" if marker.kind == "sub" else "superscript"
                if role in scripts:
                    self.fail("Duplicate script")
                self.take()
                arg = (
                    Node("prime", "′", marker.start, marker.end)
                    if marker.kind == "prime"
                    else self.argument(d + 1)
                )
                scripts[role] = replace(arg, role=role)
            if scripts:
                children = (
                    replace(base, role="base"),
                    *(scripts[k] for k in sorted(scripts)),
                )
                base = Node(
                    "scripts",
                    "",
                    base.start,
                    self.tokens[self.i - 1].end,
                    children,
                    warnings=("Script meaning unspecified",),
                )
            items.append(base)
            need = False
        if need and (items or not empty):
            self.fail("Missing operand")
        warnings = (
            ("Juxtaposition unspecified",)
            if any(
                a.kind != "operator" and b.kind != "operator"
                for a, b in zip(items, items[1:], strict=False)
            )
            else ()
        )
        return Node(
            "sequence",
            "",
            start,
            self.tokens[self.i - 1].end if items else start,
            tuple(items),
            warnings=warnings,
        )

    def argument(self, d: int) -> Node:
        self.check(d)
        t = self.current
        if t.value == "{":
            return self.group(d)
        if t.kind not in ("identifier", "number"):
            self.fail("Expected grouped or simple argument")
        self.take()
        return Node(t.kind, t.value, t.start, t.end)

    def group(self, d: int, align: bool = False) -> Node:
        t = self.take("{")
        body = self.sequence(d, {"}"}, align)
        return Node(
            "group", "", t.start, self.take("}").end, (replace(body, role="body"),)
        )

    def literal(self) -> str:
        start = self.take("{").end
        while self.current.value != "}":
            self.take()
        return self.raw[start : self.take().start]

    def atom(self, d: int, align: bool) -> Node:
        t = self.current
        if t.value == "{":
            return self.group(d + 1, align)
        if t.value == "begin":
            return self.table(d + 1)
        if t.value in ("left", "(", "[", "|"):
            sized = t.value == "left"
            if sized:
                self.take()
            opening = self.current.value
            if opening not in ("(", "[", "|"):
                self.fail("Expected opening delimiter")
            self.take()
            close = {"(": ")", "[": "]", "|": "|"}[opening]
            body = self.sequence(d + 1, {"right" if sized else close})
            if sized:
                self.take("right")
            end = self.take(close).end
            return Node(
                "fenced",
                opening + close,
                t.start,
                end,
                (replace(body, role="body"),),
                warnings=("Bar meaning unspecified",) if opening == "|" else (),
            )
        if t.kind == "number":
            number = self.take().raw
            while self.current.kind == "number":
                number += self.take().raw
            if self.current.value == ".":
                number += self.take().raw
                if self.current.kind != "number":
                    self.fail("Missing decimal digits")
                while self.current.kind == "number":
                    number += self.take().raw
            return Node("number", number, t.start, self.tokens[self.i - 1].end)
        if t.kind == "identifier":
            return self.argument(d)
        if t.value == "right" or t.value not in commands | formats | set(
            large.values()
        ):
            self.fail("Expected atom")
        v = self.take().value
        if v in large.values():
            return Node("large", v, t.start, t.end)
        if v in functions:
            return Node("function", v, t.start, t.end)
        if v in ("text", "textrm", "operatorname"):
            value = self.literal()
            if v == "operatorname":
                value = value.replace(" ", "")
                if value not in functions:
                    self.fail("Unknown function", "UNSUPPORTED_STRUCTURE")
            elif not value.strip() or not re.fullmatch(r"[a-zA-Z0-9 +=.,-]+", value):
                self.fail("Unsupported literal", "UNSUPPORTED_STRUCTURE")
            return Node(v, value, t.start, self.tokens[self.i - 1].end)
        args: list[Node] = []
        if v == "frac":
            args = [
                replace(self.argument(d + 1), role=r)
                for r in ("numerator", "denominator")
            ]
        elif v == "sqrt":
            if self.current.value == "[":
                self.take()
                args.append(replace(self.sequence(d + 1, {"]"}), role="index"))
                self.take("]")
            args.insert(0, replace(self.argument(d + 1), role="radicand"))
        else:
            arg = self.group(d + 1)
            if v == "mathrm":
                parts = arg.children[0].children
                if (
                    len(parts) != 1
                    or parts[0].kind != "identifier"
                    or not parts[0].value.isascii()
                ):
                    self.fail(
                        "Only one Latin letter in roman font", "UNSUPPORTED_STRUCTURE"
                    )
            args.append(replace(arg, role="body"))
        return Node(v, "", t.start, self.tokens[self.i - 1].end, tuple(args))

    def table(self, d: int) -> Node:
        if self.in_table:
            self.fail("Nested table", "UNSUPPORTED_STRUCTURE")
        self.in_table = True
        start = self.take().start
        name = self.literal()
        if name not in ("matrix", "bmatrix", "pmatrix", "aligned", "cases"):
            self.fail("Unsupported environment", "UNSUPPORTED_STRUCTURE", name)
        rows: list[Node] = []
        aligned = name == "aligned"
        width = 2 if aligned or name == "cases" else 0
        while True:
            if len(rows) >= self.limits.dimension:
                self.fail("Row limit", "RESOURCE_LIMIT_EXCEEDED")
            cells: list[Node] = []
            while True:
                if len(cells) >= self.limits.dimension:
                    self.fail("Column limit", "RESOURCE_LIMIT_EXCEEDED")
                cell = self.sequence(
                    d,
                    {"&", r"\\", "end"},
                    aligned and bool(cells),
                    aligned and bool(rows) and not cells,
                )
                cells.append(replace(cell, role=f"column[{len(cells)}]"))
                if self.current.value != "&":
                    break
                self.take()
            width = width or len(cells)
            if width != len(cells):
                self.fail("Wrong column count")
            rows.append(
                Node(
                    "row",
                    "",
                    cells[0].start,
                    cells[-1].end,
                    tuple(cells),
                    f"row[{len(rows)}]",
                )
            )
            if self.current.value == "end":
                break
            self.take(r"\\")
            if self.current.value == "end":
                break
        self.take("end")
        if self.literal() != name:
            self.fail("Environment mismatch")
        self.in_table = False
        return Node("table", name, start, self.tokens[self.i - 1].end, tuple(rows))
