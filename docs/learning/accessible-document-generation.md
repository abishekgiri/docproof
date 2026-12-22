# From page geometry to a reading sequence

PDF coordinates tell us where ink appears. A heading or paragraph expresses a relationship. A reader navigating by heading needs a meaningful hierarchy. Two columns can share baselines while their sentences should be read separately. In [the exporter](../../src/docproof/review_export.py), a supplied map names roles. Native glyph order supplies a consistency check. A provisional line dump carries an uncertainty warning.

HTML gives the article a title, page headings and paragraphs. MathML adds an expression tree. In `x^2`, msup contains the base and exponent. A fraction has ordered children. A screen reader can use a browser's accessibility tree and a math engine to expose those relationships via speech or braille. Spoken output and navigation depend on that particular stack. Pixel appearance cannot predict whether a user can return from a denominator to its parent.

Injection happens when data is interpreted as instructions. Escape ordinary text at its HTML insertion point. For math, accept a small grammar, generate elements from an allowed tree and validate that tree. Never compile the input. Internal source links let a reviewer inspect the page without a network request.

## Exercise

From the repository after [setup](../research/phase5.md), count slots, compare warnings and test a duplicate export to a new scratch folder.

```sh
p=.venv/bin/python
d=outputs/phase5/release
$p -m docproof.review validate --manifest "$d/bulletin/manifest.json"
$p -c 'from pathlib import Path
for f in Path("outputs/phase5/release").glob("*/draft.html"):
 s=f.read_text()
 print(f.parent.name,s.count("<math "),s.count("Unverified"),"Partial research draft" in s)'
work=$(mktemp -d)
for attempt in 1 2; do
  $p -m docproof.review export --manifest "$d/series/manifest.json" --mode draft --output "$work/draft.html"
done
```

The second write should fail. Open the first output locally. Use Tab, Shift+Tab and Enter to reach the source for the radical. Compare the extent of the bar against the preview. Then follow the [manual matrix](../research/accessibility-test-matrix.md). Record actual navigation and speech, including any point where the cursor gets lost.
