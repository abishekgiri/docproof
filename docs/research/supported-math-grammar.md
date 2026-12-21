# DocProof notation 1

Frozen before parser implementation. This is a notation language with TeX-like spellings, no macro expansion, layout engine or semantic evaluation. Positions are zero-based half-open Python Unicode code point offsets in the unchanged input (including CR and LF).

    expression = item { item }
    item = atom [ sub [ sup ] | sup [ sub ] ]
    sub = "_" argument
    sup = "^" argument | "'"
    argument = "{" expression "}" | letter | digit | symbol
    atom = number | letter | symbol | function | group | fenced | table
         | \frac argument argument | \sqrt [ "[" expression "]" ] argument
         | \overline group | \mathrm group | \text literal | \textrm literal
         | \operatorname name | operator
    group = "{" expression "}"
    fenced = matching () [] or || around expression, optionally paired \left and \right
    table = \begin{env} row { \\ row } [ \\ ] \end{env}
    row = expression { & expression }

ASCII letters individually, Greek α through ω and Γ Δ Θ Λ Ξ Π Σ Υ Φ Ψ Ω directly or by standard names (epsilon ε, phi φ, no variant commands or final sigma command), ∞ or \infty. Numbers are digit runs with optional dot and required following digits. Unbraced script and fraction arguments consume one symbol, so x^12 leaves 2 outside. Operators + - − * / = < > ≤ ≥ ≠ × ÷ · ± and \le(q), \ge(q), \ne(q), \times, \div, \cdot, \pm. Large operators \int \sum \prod attach scripts, with display sums/products using stacked limits. Functions sin cos tan log ln exp via control word or \operatorname with spaced letters. Literal braces contain nonempty plain ASCII alphanumerics, spaces and +-=., only. Roman font limited to a single Latin identifier. Only one prime per base.

Require operands around binary operators, allow unary signs. No precedence evaluation. Bars and adjacency are uncertain. Matrices matrix, pmatrix, bmatrix are rectangular, cases and aligned have two columns. No nested tables. Aligned permits empty initial cells on continuation rows, leading relation on right and empty spacing groups there. No other empty groups. No arbitrary TeX environments, wrappers, fonts, explicit limits, URLs, macros or dynamic commands. Reject unsupported characters and incomplete input.

Comparison v1 ignores ASCII math whitespace and thin space command \, outside literals (including between number digits), normalizes symbol spellings above and orders scripts by role. Argument braces delimit full sequences. Ignore a redundant single atom group or a sole wrapper around a cell, preserve multi-item grouping elsewhere and script bases. Keep literal spaces, explicit delimiters, font, accent, signs, dot, function spelling family and table environment. No Unicode folding, implicit multiplication, term sorting or simplification. Raw tokens retain spacing even where display approximates it.

Default ceilings 4096 code points, 1024 tokens, 24 nested scopes, 12 rows and columns, 65536 UTF-8 XML bytes, XML depth 96 and 4096 elements. Limits may be tightened. Version changes require new evidence.
