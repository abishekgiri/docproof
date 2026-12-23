# Why the pipeline failed

[Case records](phase6a1-results.json) · [Original judgments](phase6-judgments.json) · [Region manifest](phase6-independent-dataset-manifest.json)

An overlap, a parse result and a routing decision are observable. A claim that the OCR or the annotation is wrong is provisional. The 177 boxes are agent-defined spans on external pages. There was no independent annotator.

## Localization

Each entry in `detection.regions` carries the reference ID, page, display and uncertainty flags, cause, assigned or best overlapping candidate, IoU, fraction of reference covered, fraction of prediction inside reference, and left/top/right/bottom prediction minus reference in pixels. An absent overlap has no associated candidate. Classify in table order after one-to-one assignment.

|Rule|Inline|Display|Example or interpretation|
|---|---:|---:|---|
|Assigned at .50|30|8|Only 21 of 38 padded crops enclose the entire annotation|
|Zero intersection with every proposal|93|0|18 on calculus continuation 1-2, 22 on statistics page 9-1|
|Eligible but lost assignment|0|0|No competition at .50|
|Best box covers at least half of each of multiple references|0|0|This narrow rule cannot exclude all mergers|
|At least 75% of best proposal inside reference|30|14|11 fragments on CS page 4-1, including vector material|
|At least 75% of reference covered|1|0|94, uncertain split, IoU .45|
|Remaining partial overlap|1|0|122, radical, IoU .27, OCR includes punctuation|

The last five miss rules together with zero intersection account for 139 misses. Both uncertain split pieces (94 and 95) missed. Removing just those leaves 38/175. Single-character reference strings are especially revealing. Of 28, 27 had zero overlap. This is a string-length diagnostic, not a count of single glyphs. The [proposal code](../../src/docproof/math_localization.py) suppresses isolated characters lacking context or grouping and scores typography, paths and geometry. The [refinement](../../src/docproof/refine.py) also depends on grouping. That is consistent with these misses. The experiment did not trace individual rejected proposals to a specific feature. Matrix columns, scripts and prose fragments expose how the unit of annotation differs from a line or component. Two unmarked pages produced four candidates.

All pages were unrotated with zero-origin visible boxes. Reproject PDF coordinates using ceil(2 × width) and ceil(2 × height), reversing y and scaling to actual device size. Maximum absolute difference across 644 detector edges was 0.4992 px or less. All 161 candidate records reproduced exactly. This checks PDFium mapping. Poppler ink trimming and agent extents can still differ locally. A global coordinate error is unlikely. Relaxing IoU to .25 adds only 22 matches.

Display status was inconsistent. Of 30 matched inline annotations, 15 predictions were called display. Of eight matched displays, three were called inline. Surrounding prose, neighboring words and grouping determine the heuristic class, whereas reference type was marked visually without an independent consistency check. Matching ignored class, so these 18 disagreements did not cause the 139 misses.

## Automatic crops

`detection.automatic` gives all 161 jobs, optional matched ID, first blocking gate, conversion reason, evidence flags and inventory counts. Gate precedence masks coexisting problems. The [production router](../../src/docproof/verification.py) withholds acceptance on unresolved evidence.

|First blocker|All|Matched|Unmatched|
|---|---:|---:|---:|
|Conversion|109|18|91|
|Source quality|7|6|1|
|Boundary|45|14|31|

OCR completed on every job. Conversion stopped on 83 unsupported commands, 19 malformed inputs and seven unsupported structures. All 52 converted outputs still had quality or boundary concerns. An alert about nearby ink is insufficient to establish truncation. Equally, 21/38 geometric containments cannot establish correct isolation. The final policy returned 109 unsupported and 52 review decisions. The 123 unpaired jobs have no paired transcription judgment.

## Eight misleading inventory discrepancies

All eight were surplus source observations in the inventory comparison, suppressed by final routing. The following attributions use native membership and projected tokens. They do not establish the intended equation.

|Case|Evidence|Likely explanation|
|---|---|---|
|A4|partial t at bottom|neighboring line crosses crop|
|A6|partial left parenthesis, 2 and right parenthesis, plus a distinct inside 2|neighbor script and delimiters|
|A24|partial p near top|adjacent line|
|A28|partial minus on right|one-symbol extent touches following ink|
|A132|partial right parenthesis|adjacent delimiter or disputed span end|
|A22, A121, B110|inside radical sign, square root present in prediction|projector represents the root structurally without a matching literal glyph|

Five boundary cases and three projection cases explain the counts without requiring OCR omissions. B110 is the automatic counterpart of A110, not an independent source. Inventory flagged 7/149 provisionally faithful A predictions and 1/28 faithful matched B predictions. Final E issued zero warnings. Character sets alone would conflate membership and representation with transcription.

## What remains uncertain

A59 and A60 reached generation limits. The nine uncertain complete cases are A11, A63, A69, A74, A94, A95, A139, A152 and A158. They remain unscored, including suspected sign and floor/ceiling reference errors in A11 and A74. All earlier judgments remain unchanged. A89 is an image label provisionally read as subscript one versus predicted lowercase ell. It is the sole evaluable converted error. Neither severity nor the reading was independently confirmed.
