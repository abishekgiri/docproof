"""Versioned evidence, separate canonical view and positional comparison."""

import json
from dataclasses import asdict, dataclass, replace
from typing import Any

from .mathml import Validation, serialize, validate
from .notation import DEFAULT, Failure, Issue, Limits, Node, Parser, Token, tokenize


def encode(data: object) -> bytes:
    return (
        json.dumps(data, sort_keys=True, ensure_ascii=True, allow_nan=False, indent=2)
        + "\n"
    ).encode()


def canonical(n: Node) -> Node:
    children = tuple(canonical(c) for c in n.children)
    if n.kind == "group" and (n.role != "item" or children[0].kind != "sequence"):
        return replace(children[0], role=n.role)
    if n.kind == "sequence" and len(children) == 1:
        child = children[0]
        if n.role.startswith("column") and child.kind == "group":
            child = child.children[0]
        return replace(child, role=n.role)
    return replace(n, children=children)


def shape(n: Node) -> list[object]:
    return [n.role, n.kind, n.value, [shape(c) for c in n.children]]


def warnings(n: Node) -> set[str]:
    result = set(n.warnings)
    for c in n.children:
        result.update(warnings(c))
    return result


@dataclass(frozen=True)
class Evidence:
    raw: str
    tokens: tuple[Token, ...]
    tree: Node | None
    provenance: dict[str, Any]
    block: bool
    xml: str | None = None
    validation: Validation | None = None
    error: Issue | None = None

    @property
    def status(self) -> str:
        if self.error:
            return self.error.category
        return "CONVERTED_UNVERIFIED" if self.validation else "PARSED_UNVERIFIED"

    def record(self) -> dict[str, object]:
        return {
            "schema": "math-1",
            "versions": dict(parser=1, grammar=1, normalization=1, converter=1),
            "status": self.status,
            "raw": self.raw,
            "tokens": [vars(t) for t in self.tokens],
            "tree": self.tree.record() if self.tree else None,
            "normalized": shape(canonical(self.tree)) if self.tree else None,
            "display": "block" if self.block else "inline",
            "mathml": self.xml,
            "validation": asdict(self.validation) if self.validation else None,
            "provenance": self.provenance,
            "warnings": self.uncertainty(),
            "error": asdict(self.error) if self.error else None,
        }

    def uncertainty(self) -> list[str]:
        result = warnings(self.tree) if self.tree else set()
        source = self.provenance.get("source")
        if isinstance(source, dict):
            crop = source.get("crop")
            if isinstance(crop, dict) and isinstance(crop.get("status"), str):
                result.add(crop["status"])
            if source.get("complete") is False:
                result.add("Incomplete crop")
        for p in (self.provenance, source):
            if isinstance(p, dict) and isinstance(p.get("warnings"), list):
                result.update(str(x) for x in p["warnings"])
        return sorted(result | {"Source fidelity unassessed"})


def parse(
    raw: str,
    provenance: dict[str, Any] | None = None,
    block: bool = False,
    limits: Limits = DEFAULT,
) -> Evidence:
    tokens: tuple[Token, ...] = ()
    try:
        tokens = tokenize(raw, limits)
        tree = Parser(raw, tokens, limits).parse()
        return Evidence(raw, tokens, tree, provenance or {}, block)
    except Failure as exc:
        return Evidence(raw, tokens, None, provenance or {}, block, error=exc.issue)


def convert(e: Evidence, limits: Limits = DEFAULT) -> Evidence:
    if not e.tree:
        return e
    try:
        xml = serialize(e.tree, e.block)
        return replace(
            e, xml=xml, validation=validate(xml, e.tree, e.block, limits), error=None
        )
    except Failure as exc:
        return replace(e, error=exc.issue, xml=None, validation=None)


def recognition(data: dict[str, Any], block: bool = False) -> Evidence:
    if data.get("status") != "RECOGNIZED_UNVERIFIED" or not isinstance(
        data.get("raw"), str
    ):
        raise ValueError("Missing recognition prediction")
    provenance = {
        k: v
        for k, v in data.items()
        if k not in ("raw", "metrics", "review", "reference", "token_ids")
    }
    return parse(data["raw"], provenance, block)


@dataclass(frozen=True)
class Difference:
    kind: str
    path: str
    reference: dict[str, object] | None
    candidate: dict[str, object] | None
    description: str


def detail(n: Node | None) -> dict[str, object] | None:
    if not n:
        return None
    return dict(
        id=n.identifier, span=[n.start, n.end], kind=n.kind, value=n.value, role=n.role
    )


def differences(a: Node | None, b: Node | None, path: str = "root") -> list[Difference]:
    def change(kind: str, message: str) -> Difference:
        return Difference(kind, path, detail(a), detail(b), message)

    if not a or not b:
        return [change("missing" if a else "additional", f"{path} absent on one side")]
    if a.kind != b.kind:
        return [change("kind", f"{path} changed from {a.kind} to {b.kind}")]
    result = []
    if a.value != b.value:
        result.append(change(a.kind, f"{path} changed from {a.value} to {b.value}"))

    def slots(n: Node) -> dict[str, Node]:
        return {
            (f"item[{i}]" if c.role == "item" else c.role): c
            for i, c in enumerate(n.children)
        }

    left, right = slots(a), slots(b)
    for key in sorted(left.keys() | right.keys()):
        result.extend(differences(left.get(key), right.get(key), f"{path}/{key}"))
    return result


def compare(a: Evidence, b: Evidence) -> dict[str, object]:
    status = "NOT_COMPARABLE"
    delta: list[Difference] = []
    if a.tree and b.tree and not a.error and not b.error:
        delta = differences(canonical(a.tree), canonical(b.tree))
        status = (
            "DIFFERENT_SUPPORTED_STRUCTURE"
            if delta
            else "IDENTICAL_SUPPORTED_STRUCTURE"
        )
    return dict(
        schema="comparison-1",
        status=status,
        differences=[asdict(d) for d in delta],
        uncertainty=sorted(set(a.uncertainty() + b.uncertainty())),
        inputs=[a.status, b.status],
    )
