# Candidate localization experiment · 19 December 2026

## Question and decision

Can an interpretable span and geometry detector improve on returning operator lines? The frozen detector passed the preliminary held-out 0.50 targets on this synthetic set. It found 28/28 supported labels at 29/30 overall precision. There were no duplicates and no missed annotated critical parts among matched crops. Strict overlap and crop isolation remain weak. Seek external localization validation before relying on crops for recognition. No recognition was evaluated.

## Corpus and freeze

[Protocol](math-annotation-guidelines.md), [split and hashes](math-split.json), [checksums](phase2a-freeze.sha256), [per-page measurements](phase2a-results.json). Each family is one permitted, locally authored ReportLab page. Development uses algebra, sentences, pairs, stacks, structures, columns, turn, media, notices and ledger (80 references, 2 negatives). Held-out uses workbook, seminar, appendix and directory (30 references, 1 negative). Workbook has numbered prompts, seminar has mixed examples and appendix has a ruled constraint table. Source runs are distinct. No copied formulas or rotated duplicates are counted. Layout families are separate but share drawing primitives, fonts and a header style. There is no validation split, external annotator or real-world localization sample.

Labels use authored advances and nominal vertical envelopes from −0.20 to +0.78 em, hand-positioned bars, image text bounds and explicit component boxes for selected complex or displaced cases. Label medium text defines support. Three development images and one vector, one held-out image and one deliberately broken map are outside scope but included overall. Simple and complex are author labels, with structural groups marked complex. PDF standard fonts are referenced, image labels use Pillow's bundled font. No external data or new distribution license. Keep fixtures local pending rights review.

The author saw reference sheets including held-out geometry for quality control before detector work. A missing raster multiplication glyph was replaced with an addition example and envelopes refined before the manifest freeze. No rule used reference coordinates or reference text as runtime inputs. This is a same-author, family-separated check, not blind independent evaluation. Tuning used development cases only. The final held-out comparison ran once after hashing detector and evaluator. Retire these test pages to development if failures inform future rule changes.

## Algorithm and operating point

Baseline accepts whole Phase 1B lines containing =, +, −, <, >, ≥ or ≤ and calls them display. Initial development run produced 40 matches among 59 predictions. Combined splits spans on prose, external punctuation and currency markers, retaining functions, short names, bracketed commas and mixed-size runs. Exclude separated parenthesized numbers. A fraction proposal joins aligned rows straddling a path 8–180 units wide and at most 3 high, within 22 units of its center. Shared rows connect nested bars. Large operators use nearby rows. Matching bracket starts and aligned equality continuations can group across blocks. Components claimed by spatial groups skip ordinary spans. Rank by additive score. Suppress later proposals at IoU ≥0.88 or when all their indices belong to an earlier path group.

Accept at 3 points. Operator with a letter or relation +3, function or marked script/root with letter +3, Greek +1. Typography adds italic +1, symbol/math font +1 and Courier −3. Geometry adds +3 for displacement above 0.16 em with size ratio below 0.86, +2 for contextual single variables, +7 for structured grouping. A lone token needs context unless grouped. The code records descriptive density, transitions, brackets and center offset without assuming all signals add value. Contextual letters get a minimum vertical envelope in geometry mode. Surrounding prose or adjacent conjunctions suggest inline, dedicated spans suggest display. Warnings and ambiguous single letters can yield uncertain. Candidate kind never determines overlap matching. The spatial variant includes context and grouping. All span variants share boundary preprocessing, so ablations are not isolated causal estimates.

## Fixed-threshold results

|Split and detector|IoU|TP / FP / FN|Precision|Recall|F1|Mean matched IoU|
|---|---:|---:|---:|---:|---:|---:|
|Dev baseline|.50|40 / 19 / 40|67.80%|50.00%|57.55%|.770|
|Dev symbols|.50|57 / 12 / 23|82.61%|71.25%|76.51%|.771|
|Dev typography|.50|57 / 5 / 23|91.94%|71.25%|80.28%|.771|
|Dev spatial|.50|74 / 3 / 6|96.10%|92.50%|94.27%|.784|
|Dev combined|.50|76 / 0 / 4|100%|95.00%|97.44%|.784|
|Dev baseline|.75|13 / 46 / 67|22.03%|16.25%|18.71%|.898|
|Dev combined|.75|35 / 41 / 45|46.05%|43.75%|44.87%|.873|
|Held baseline|.50|10 / 9 / 20|52.63%|33.33%|40.82%|.780|
|Held combined|.50|29 / 1 / 1|96.67%|96.67%|96.67%|.775|
|Held baseline|.75|3 / 16 / 27|15.79%|10.00%|12.24%|.909|
|Held combined|.75|12 / 18 / 18|40.00%|40.00%|40.00%|.865|

At .50, held baseline versus combined recall was 0 vs 11 of 11 inline, 10 vs 18 of 19 display, 10 vs 27 of 28 simple and 0 vs 2 of 2 complex. At .75 combined matched 3/11 inline and 9/19 display. Both found the broken-map region at .50 using surviving operators and missed the raster. All four unsupported development regions were missed. At .50 held classification was correct for 10/10 baseline matches and 27/29 combined. The combined detector deferred two, one variable and the missing-map example. Typed precision was 10/11 inline and 17/17 display. No predicted inline baseline denominator. The directory accounted for two baseline FPs and one combined FP. Held proposals per page fell at 4.75 and 7.50 respectively, with 2.25 and 0.25 FPs per page. No duplicates for either at either threshold. Undefined ratios are null. Zero-valued missing counter keys mean zero. Arrays of matched pairs use zero-based prediction and reference positions.

## Crop audit and timing

The first combined development run had four incomplete matches at 8 pixels, including a split interval and two critical matrix row envelopes. Preserving internal commas and increasing padding to 10 pixels at 144 DPI yielded 76/76 complete development matches, including 40/40 labeled components. Baseline contained 40/40 matches but retained none of the 40 annotated components across the full development set. Held baseline and combined had 100% mean coverage and full containment of 10 and 29 matches respectively, no crop generation failures or adjacent equation number overlaps. End-to-end containment was 10/30 and 29/30. Critical retention was 0/7 and 7/7. Absence of critical annotations for most expressions limits this measure.

Mean fraction of padded crop area outside its matched label was 39.25% baseline and 43.43% combined. This includes white space. A separate post-hoc audit of saved artifacts found nonmember nonspace character boxes with positive intersection in 0/10 and 11/29 held matches respectively, versus 0/40 and 8/76 development matches. The match sets differ. For example, workbook p1-c1 includes neighboring punctuation. No detector settings changed after the held run.

One timed CLI invocation per page including startup, output, crop and overlay work, excluding reference drawing. Mean milliseconds baseline/combined were 201.84/184.12 development and 183.20/183.60 held. These environment-specific timings do not establish a speed advantage. Apple Silicon, Python 3.12.7, DocProof 0.3.0, pypdfium2 5.15.2, PDFium 159.0.8149.0, Pillow 13.0.0, ReportLab 4.5.1, no sampling or training.

## Error register

- Directory p1-c1 in combined flags the room range A - B as a subtraction-like span. Look for named room ranges and similar prose contexts in a new set.
- Seminar reference 10 is raster only. See the page image object and red reference. Without OCR or other independent evidence record lack of coverage.
- Appendix reference 1 contains a null mapping. The rectangle overlaps successfully but missing Z cannot be trusted. Keep the uncertainty warning.
- Workbook and table strict failures reflect tight ink versus nominal cell envelopes. Investigate alternative ink annotations with independent reviewers. Interval clipping, missing scripts, fraction splitting, extraneous prose, merged neighbors, duplicated proposals, equation tags, code and rotation remain regression risks.
- The baseline misses embedded regions by including the surrounding sentence. On ledger it mistakes code for math. Monospaced filtering can reject genuine formulas too. No arbitrary font, scan or real lecture-note generalization is established.

## Reproduction

At repository root run README setup, then the following in a fresh checkout. Existing run folders are protected. Change the output path for a development replay. Only run held with the frozen configuration to reproduce a result, never as an iteration loop.

```sh
shasum -a 256 -c docs/research/phase2a-freeze.sha256
.venv/bin/python -m scripts.math_cases
.venv/bin/python -m scripts.math_review
.venv/bin/python -m scripts.evaluate_math outputs/math-v1 outputs/dev-v1 dev
.venv/bin/python -m scripts.evaluate_math outputs/math-v1 outputs/held-v1 held
.venv/bin/python -m scripts.math_report
```

Source PDFs and labels are under outputs/math-v1. Each detector subdirectory contains page evidence, named crop subfolders, predicted overlays, reference comparisons and review.png. Overlay colors in evaluation are keyed to 0.50. Use saved JSON for the .75 comparison. Durations vary.
