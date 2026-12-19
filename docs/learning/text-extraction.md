# Reading a PDF as evidence

## 1. What does a stored character mean?

A drawing instruction can position a font-specific code on a baseline. The font supplies a glyph shape. A ToUnicode table can translate the code into one or more Unicode values. Missing or incorrect translations can leave a visually perfect page with unusable text. An image can show words without containing text instructions at all.

Run the README example. In columns.json the first R has native index 0, code 82, origin (40,300), size 11 and Helvetica-Bold. Its ink starts around x=40.803. The origin is the drawing location. The box describes estimated glyph extent. Neither alone proves the glyph is visible.

## 2. Why keep two texts and an array?

A ligature can draw two letters with one glyph. An accent can be a second combining code point on a base letter. A supplementary character can use two UTF-16 units. PDFium also inserts spaces and CRLF between runs. On the column page records 14 and 15 are line breaks with no area. Dropping those records would shift later indices.

Our deliberately inconsistent mapping fixture draws ABCD. The first code maps to a fi ligature that PDFium expands. The second maps to e followed by U+0301, the third to mathematical bold A using two units, and the fourth to zero. The range result ends with U+FFFE while bounded text omits that value. Seven records yield six Python characters in the range. Native record 6 maps to text index 6, which cannot index this six-character Python string. Inspect mapping.json. This is a mapping stress test, not a supplementary font rendering demonstration.

## 3. From a baseline to a reading order

In scripts.json the main text sits at y=245, the small 2 at y=253 and i at y=240. All three belong to one line candidate. Flattening into text loses vertical meaning. Keeping the original coordinates allows later research to inspect the displacement. A stacked fraction additionally contains a vector line. No text-only comparison captures that bar.

The column fixture draws the right body before the left. The raw order therefore differs from our intended order. The heuristic groups nearby lines, partitions the page around its midpoint and places the left body first. A tagged PDF may define structure independently. Correct visual sequence for a given task still needs human judgment. Try changing a reference heading width in a separate local experiment and check when the column assumption fails.

## 4. What can we conclude?

Blank, raster and vector fixtures can all return empty strings. Object counts separate those examples. A hidden text layer can return extra words. The source could be an export, photograph or scan. Avoid inferring its history from one signal.

Character error rate counts insertions, deletions and substitutions in the shortest edit sequence divided by reference length. Reordering a paragraph can incur many edits. A missing minus can incur only one and change the entire meaning. Measure layout, transcription and later mathematical fidelity separately. See [the actual experiment](../research/phase1b.md) and [the rules](../architecture/prototype.md).
