# Read an equation as evidence

Start with `A-B`. The original crop shows a minus. The recorded model output `A \cdot B` contains a multiplication dot. Ask four different questions.

|Question|What answers it?|
|---|---|
|Does the string belong to our language?|A successful complete parse. Both do.|
|Did the layout retain the supplied symbols and relationships?|Check the ordered output tree. Each of these can be represented accurately.|
|Do the expressions mean the same thing?|This needs mathematical assumptions. Even if x+x equals 2x in ordinary arithmetic, their notation differs.|
|Which string is faithful to the PDF?|Inspect independent source evidence. Parsing both cannot choose.|

## From characters to nodes

A formal language is a set of strings. A grammar is a finite description of how to build them. A lexer first partitions a string into tokens. In `A \cdot B` the identifier A occupies [0,1), a space [1,2), the operator [2,7), another space [7,8) and B [8,9). The operator token retains its raw control word and its normalized value ·. Check any token with `raw[start:end]`. Offsets count Unicode code points. The end belongs to the next span. A command consumes its full name, so an unknown longer word cannot borrow a valid prefix.

Syntax analysis groups the tokens. In the context-free rule `fraction → \frac argument argument`, each argument can itself contain a fraction. Recursive descent implements this by calling the argument parser twice. A braced argument calls the sequence parser again. This is recursion. Consuming a simple letter is a base case. A missing brace or denominator produces a positioned error. Limits cap recursion before the Python stack is exhausted. A successful top-level parse must reach the end.

A concrete parse tree could retain every grammar production and delimiter. An abstract syntax tree keeps selected relationships. Our notation tree is a specialized abstraction with separate raw tokens, ordered child tuples, roles and spans. For `E=mc^2` the root sequence contains E, =, m and a scripts node covering [3,6). That node has base c and superscript 2. The parser never has to decide whether mc means a product. In `x^12` one unbraced token belongs to the script. Try `x^{12}`.

Operator precedence is a rule for binding operators. In typical arithmetic multiplication binds more tightly than addition. Our infix sequence for `a+b*c` records five items. A semantic parser might build an addition with a multiplication child. Here only observed grouping such as `(a+b)c`, fraction arguments and postfix scripts supply those relationships. The distinction also matters for `f(x)` and `|A|`.

## From nodes to markup

XML represents nested elements with optional attributes. A namespace identifies the vocabulary even if another format uses the same local name. The default namespace on math applies to descendants. A depth-first traversal lays out children first, then wraps them. For `\frac a b` this yields

```xml
<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline"><mrow><mfrac><mi>a</mi><mi>b</mi></mfrac></mrow></math>
```

Presentation MathML puts the numerator first. Content MathML could specify mathematical operations. Reversing the two mi children leaves legal XML and changes the fraction. The validator compares ordered positions and values with the layout plan. A mistake shared by the plan and writer needs a separate check. That is why the experiment freezes hand-authored structures.

## Comparison and safe practice

Normalization builds another tree for comparison. `x_1` and `x_{1}` share a shape. `\text{a b}` and `\text{ab}` differ. We never sort terms or erase signs. Traversal compares roles and values from the root downward. A changed node kind stops descent at that location. Ordered items use positions, so an insertion can cause several later differences. This is a simple explanation, not a minimal edit algorithm. Lexing and traversal are linear in bounded input and tree size except for operations such as sorting sibling keys during comparison (up to O(n log n)) and string building. Recursion uses space proportional to nesting, and evidence retains tokens, tree and markup.

Treat predictions as data. Never compile the supplied commands. Unknown commands fail before layout. Fixed element names, XML escaping, resource ceilings and exclusive file creation protect separate boundaries. Preserve the original even when a case is rejected.

## Terminal lab

From the repository root after the [locked install](../research/phase3.md#replay), run

```sh
work=$(mktemp -d)
printf '%s' 'E=mc^2' > "$work/ref.tex"
printf '%s' 'E=mc^3' > "$work/pred.tex"
.venv/bin/python -m docproof.math_convert --input "$work/ref.tex" --mathml-output "$work/ref.mml"
.venv/bin/python -m docproof.math_compare --reference "$work/ref.tex" --candidate "$work/pred.tex" --output "$work/diff.json"
.venv/bin/python -c 'import json,sys; print(json.load(open(sys.argv[1]))["differences"])' "$work/diff.json"
.venv/bin/python -m docproof.math_convert --display --latex '\sum_{j=0}^{4} h f(jh)'
.venv/bin/python -m docproof.math_convert --latex '\frac{x}'
```

1. Predict the superscript span before reading the difference. It is [5,6) on both sides.
2. Try changing only braces around the exponent. Inspect tokens and normalized structure separately.
3. Remove display mode. Compare munderover with msubsup and locate the lower limit.
4. The final command intentionally exits 1. Find the missing argument position. Substitute a nested fraction and sketch the denominator tree before checking it.
5. Compare [the stored predictions](../research/phase3-results.json) for switching-3. Explain why a missing row cannot be recovered from valid XML. Study formal grammars, recursion, Unicode, tree traversal, XML namespaces and experimental controls before designing an independent source check.
