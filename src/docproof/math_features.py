"""Observed signals and additive evidence terms. Scores are not probabilities."""

import re
import unicodedata
from dataclasses import dataclass

from .text_models import Character


@dataclass(frozen=True)
class Rules:
    operators: str = "=+−*/<>≤≥≠×÷±∈→-"
    functions: str = "sin cos tan tanh exp log ln lim max min"
    threshold: int = 3
    duplicate_iou: float = 0.88


RULES = Rules()


def signals(
    chars: list[Character], rules: Rules = RULES
) -> dict[str, float | bool | None]:
    s = "".join(c.char or "�" for c in chars)
    fonts = [c.font.lower() for c in chars if c.font]
    ys = [c.origin[1] for c in chars if c.origin]
    sizes = [c.size for c in chars if c.size]
    ops = sum(c in rules.operators for c in s)
    return dict(
        operators=ops,
        density=ops / max(1, len(s.strip())),
        letter=any(c.isalpha() for c in s),
        relation=any(c in "=<>≤≥≠" for c in s),
        greek=any("GREEK" in unicodedata.name(c, "") for c in s),
        unicode_math=any(
            unicodedata.category(c) == "Sm" or 0x1D400 <= ord(c) <= 0x1D7FF for c in s
        ),
        bracket=any(c in "()[]{}" for c in s),
        special=any(c in "∫∑∏√²³¹" for c in s),
        function=bool(
            re.search(r"\b(?:" + rules.functions.replace(" ", "|") + r"|[A-Za-z])\(", s)
        ),
        italic=any("italic" in f or "oblique" in f for f in fonts) if fonts else None,
        math_font=any("math" in f or "symbol" in f for f in fonts) if fonts else None,
        transitions=sum(a != b for a, b in zip(fonts, fonts[1:], strict=False))
        if fonts
        else None,
        size_ratio=min(sizes) / max(sizes) if sizes else None,
        shift=(max(ys) - min(ys)) / max(sizes) if ys and sizes else None,
        code=any("courier" in f for f in fonts) if fonts else None,
    )


def terms(
    f: dict[str, float | bool | None], typography: bool, geometry: bool
) -> dict[str, int]:
    out = {}
    if f["operators"] and (f["letter"] or f["relation"]):
        out["operator with operand"] = 3
    if f["function"] or f["special"] and f["letter"]:
        out["function or script symbol"] = 3
    if f["greek"]:
        out["Greek"] = 1
    if typography:
        if f["italic"]:
            out["italic"] = 1
        if f["math_font"]:
            out["symbol font"] = 1
        if f["code"]:
            out["monospaced ambiguity"] = -3
    if geometry and (f["shift"] or 0) > 0.16 and (f["size_ratio"] or 1) < 0.86:
        out["displaced smaller run"] = 3
    if geometry and f["context"] and f["single"]:
        out["variable context"] = 2
    return out
