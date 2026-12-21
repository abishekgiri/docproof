# Preserving mathematical notation

## Standards and access

The [W3C introduction](https://www.w3.org/Math/whatIsMathML.html) describes a structured way to exchange mathematics. [MathML 3, second edition](https://www.w3.org/TR/MathML/) is a Recommendation dated 10 April 2014. Presentation markup records arrangements such as a numerator above a denominator. Content markup can assert an operation such as division. A stack can have other meanings, so DocProof emits only presentation structures.

[MathML Core](https://www.w3.org/TR/mathml-core/) is the browser-oriented subset. The reviewed publication is a Candidate Recommendation Snapshot dated 24 June 2025. [MathML 4](https://www.w3.org/TR/mathml4/) is a Working Draft dated 18 December 2026. An editor's draft is a moving work product and can differ from either published snapshot. We rely on neither universal implementation nor inferred intent. The fixed local profile is smaller and makes no claim of complete conformance.

[WCAG 2.1](https://www.w3.org/TR/WCAG21/) and [2.2](https://www.w3.org/TR/WCAG22/) are Recommendations. Consider non-text alternatives (1.1.1), programmatic relationships (1.3.1), meaningful order (1.3.2) and images of text (1.4.5) alongside [WAI guidance](https://www.w3.org/WAI/tutorials/images/textual/). Keep the visual crop for inspection and offer navigable structure where supported. A perfectly spoken wrong denominator is still a failure. Later studies need keyboard navigation, speech and braille with actual readers, browser and assistive technology combinations, fallback behavior and author review. A rendering screenshot answers none of those questions.

## Converter experiment

First candidate [latex2mathml](https://github.com/roniemartinez/latex2mathml), [PyPI](https://pypi.org/project/latex2mathml/). Installed 3.81.1 (MIT per distribution metadata) alone in a disposable Python 3.12.7 environment. One package resolved, approximately 312 KiB package and 32 KiB metadata on disk before use. Reproduce outside the application environment with a fresh output path.

```sh
uv venv --python 3.12 outputs/converter-test
uv pip install --only-binary :all: --python outputs/converter-test/bin/python latex2mathml==3.81.1
outputs/converter-test/bin/python - <<'PY'
from latex2mathml.converter import convert
from xml.etree.ElementTree import fromstring
for s in r'x+;x};\oops{x};\frac{x};\sqrt[3]{π};\frac{x}{2};\sum_{i=0}^n;\begin{matrix}a&b\\c\end{matrix};\begin{aligned}x&=1\\y&=2\end{aligned};x^2_3;α≤β'.split(';'):
    try:
        m = convert(s)
        print(s, m)
        fromstring(m)
    except Exception as error:
        print(type(error).__name__)
PY
```

|Observed input group|Result in this probe|
|---|---|
|Indexed radical, fraction, paired scripts, sum limits|XML parsed, mroot, mfrac and msubsup with expected local order|
|Trailing plus and closing brace|Both returned XML. The stray brace became an identifier.|
|Unknown command|Literal command in mi|
|Missing denominator|Well-formed XML with a one-child mfrac|
|Ragged matrix|Different column counts accepted|
|Aligned|ElementTree ParseError on returned markup|
|Greek inequality|All three symbols emitted as mi, including ≤|

These are version-specific observations on benign strings. No general vulnerability claim. Extra validation, source mapping and another parser would still be necessary. A single bounded tree and standard XML writer give tighter control.

## Reuse boundary

- [pylatexenc](https://pylatexenc.readthedocs.io/) documents token readers, walkers, macro contexts and source locations (3.0beta2 docs). A plausible general front end, but tolerances, context, table shape, script roles and allowlisting still need policy. Defer until a larger authorized language warrants adaptation.
- [SymPy parsing](https://docs.sympy.org/latest/modules/parsing.html) documents experimental LaTeX handling, including ANTLR accepting a prefix of a trailing subtraction and Lark rejecting malformed expressions. Symbolic evaluation can combine terms or change order. No CAS in this path.
- [MathJax 4.1](https://docs.mathjax.org/en/latest/) offers a future comparison renderer and accessibility functionality. Its [safe extension](https://docs.mathjax.org/en/latest/options/safe.html) can filter URLs, styles, IDs and classes. These controls do not enforce our grammar. No JavaScript runtime or dynamic rendering here.
- [Python XML security](https://docs.python.org/3.12/library/xml.html) motivates bounding markup before parsing and excluding declarations and expansion pathways. Reuse ElementTree for construction, escaping and internal round-trip checks. No external XML intake or schema fetching.
- DocProof supplies the [restricted grammar](supported-math-grammar.md), position-preserving lexer, recursive descent, provenance join, ordered comparison and experiment. Context-free productions describe nesting. Contextual checks enforce paired environment names and row widths. Infix precedence, implied products, arbitrary mathematical equivalence and visual evidence require separate assumptions. See the [worked examples](../learning/math-representation.md).
