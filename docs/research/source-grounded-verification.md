# Does rendering catch natural transcription errors?

**No incremental detections on this sample.** The only natural error that reached rendering was visually accepted. All three evaluation warnings came from a leading-script test. This narrow experiment cannot establish how visual comparison behaves on a broader set of renderable errors.

## Evidence and separation

Use the 177 Phase 6A A jobs, independent of detector success. Their agent-marked boxes were trimmed from Poppler page views and used for PDFium crops with four white border pixels. Trust here extends to file identity and a fixed crop, not independent mathematical truth. The private reference string keyed by decimal region ID pairs with the hashed prediction in each case. The reference manifest and OCR receipts are pinned. No B job enters this comparison.

The local model produced 175 complete outputs. The provisional labels are 101 faithful, 48 formatting or visually equivalent alternatives, 16 structural errors, one symbol error and nine ambiguous. Set aside the two generation-limit cases and nine ambiguous cases. All 17 remaining errors were previously flagged as potentially critical. Consequently error recall and critical recall coincide. Alternative formatting does not imply mathematical equivalence.

Conversion is a separate axis. Of 175 complete outputs, 83 converted, 60 used unsupported commands, one an unsupported structure and 31 were malformed. Both generation-limit cases carry unsupported-command labels in the historical parse field. Their empty receipt replays are excluded. Among 166 scored cases only 81 converted, including 80 faithful and one incorrect. The evaluation slice had 44 converted of 100. Seven of eight evaluation errors therefore never had a visual comparison.

## Prototype

1. [Prepare](../../scripts/pivot_prepare.py) reads raw receipts, parses under grammar v1 and reserializes validated inline MathML. No execution of raw TeX. The [offline browser](../../scripts/pivot_render.cjs) handles only that locally generated file. It rejects foreign elements and active attributes, blocks external requests, limits dimensions, records token rectangles and screenshots the expression at 44 px. Never substitute downloaded markup.
2. [Compare](../../scripts/pivot_visual.py) verifies the crop hash. Threshold grayscale below 190, trim to ink, resample to 64 × 32 by box averaging, retain pixels with intensity at least 64 in the white-on-black mask. In each direction measure the fraction of ink outside one pixel of the other mask. Weight the mean by .75 and add .25 times the absolute log aspect ratio difference capped at one. Warn above .42 and provisionally accept below .22.
3. Translate PDF glyph centers to unit crop coordinates with inverted y. Include inside and partial observations. Map browser token centers to the trimmed render, dividing multicharacter boxes evenly and normalizing hyphen to minus. Greedily match equal characters by nearest unused center in browser order. Track missing and additional characters, mean distance and script, radical, fraction and row containers. A displacement above .20 or residual identity flags geometry. With no pair, displacement defaults to one.
4. Combined warns for an orphan leading caret or underscore, or for joint visual and geometric discrepancy with source glyphs. It accepts only with source glyphs, low visual distance, complete identity matching, mean shift below .10 and no source or boundary flags. All other cases defer. The explicit structural rule is the orphan check. Container tags are diagnostic, without a validated semantic tree alignment. This is a research decision simulation only.
5. Persist actions before [scoring](../../scripts/pivot_score.py). No inference comparison uses the correct transcription. Source text and the raster originate in the same PDF and can share defects. The controls include frozen inventory B and quality-aware E. An internal finding is different from a final warning.

## Fixed evaluation subset

All fractions below use the 100 scored A cases from seven contributing documents. Eight errors came from four documents. Warnings are explicit discrepancies. False warnings divide by faithful cases. Incorrect acceptance divides by errors. Risk divides by acceptances. Undefined means the denominator is zero.

|Method|Critical recall|Warning precision|False warnings|Accepted|Incorrect acceptance|Risk|Deferred|
|---|---:|---:|---:|---:|---:|---:|---:|
|Accept all|0/8|undefined|0/92|100/100|8/8|8/100|0/100|
|Abstain all|0/8|undefined|0/92|0/100|0/8|undefined|100/100|
|Frozen E|0/8|undefined|0/92|5/100|0/8|0/5|95/100|
|Inventory B|0/8|0/2|2/92|39/100|0/8|0/39|59/100|
|Orphan script|3/8|3/3|0/92|0/100|0/8|undefined|97/100|
|Visual|0/8|undefined|0/92|36/100|1/8|1/36|64/100|
|Combined|3/8|3/3|0/92|8/100|0/8|0/8|89/100|

A123, A143 and A173 triggered the orphan rule. A147 was malformed without that signal. A165, A168 and A176 had unsupported commands. A89 had image overlap and no native glyphs. Its distance .110 accepted an apparent ell for one visually. Combined deferred. Inventory accepted every combined acceptance. Frozen E shared only three of eight, so the change also dropped two E acceptances. There is no evidence for a uniquely useful visual acceptance set.

All eight evaluation errors were inline. Combined accepted 7/88 inline and 1/12 display, with display recall undefined. It deferred on all 24 complex cases including one error. It accepted 8/76 simple cases and warned on 3/7 simple errors. Development yielded 8/9 errors warned for both combined and orphan. Pooling would inflate the headline to 11/17, driven by repeated scripts. Visual alone falsely warned on faithful A15, distance .495 despite six matched glyphs. The rendering engine and styling differ, but this experiment cannot attribute the failure to any single font effect.

## Uncertainty and cost

Sample documents with replacement within each partition, keeping every eligible case in a sampled document together. Use 1,000 draws with seed 61 and nearest ordered 2.5th and 97.5th percentiles. Combined evaluation recall spans 14.3–80.0% (998 defined draws), coverage 2.1–12.9% (1,000), and deferral 83.1–94.8% (1,000). Precision was 100% in all 978 defined draws and risk zero in 998. These degenerate intervals cannot represent unseen failures. Three warnings cannot establish 80% population precision. [JSON](phase6a1-results.json) includes counts, ratios, valid draws and intervals by method and partition, plus descriptive category counts without subgroup intervals. Null denotes undefined.

Across 177 cases Python reading, hash checks, comparisons when possible and action lookup took median .562 ms, peak process RSS 59,293,696 bytes. Chrome via Node took 7.10 s for 83 natural renders plus eight probes, reported maximum RSS 197,312,512 bytes, median natural render 66.67 ms. Browser process-tree totals are unknown. Stored frozen verification took median 140.92 ms per A job including other operations. Inventory and E share this pass. Constant rules were evaluated in the shared Python loop. These are component costs, not isolated end-to-end speedups. Recognition was cached and excluded.

## Controlled diagnostics, excluded from every natural score

|Source and change|Original → altered visual distance|Observation|
|---|---|---|
|A0 exponent becomes subscript|.027 → .278|Defers, no explicit warning|
|A4 exchange fraction numerator and denominator|.105 → .337|Mean shift .624, still no visual warning|
|A20 plus becomes minus|.055 → .059|Both visually accepted, identity changes|
|A121 move subscript outside radical|.240 → .442|Visual warning on altered scope|
|A62 four-entry column versus three entries|.834 → .669|Both warn, removing a row improves distance|
|A128 invented two-row versus one-row expression|.695 → .594|Both warn against an unrelated single-line source|

The last two use partial or invented hypotheses because the natural strings did not convert. A62 omits the surrounding assignment and brackets. A128 is a negative control for gross layout disagreement only. Neither establishes equation row completeness. Mask stretching, margins, hinting, math fonts, baseline differences and kerning can dominate small edits. Browser token boxes include layout space. Ligatures and compound delimiters can map multiple glyphs to one character or the reverse. Unicode aliases, inferred reading order, repeated symbols and root signs represented by structure defeat literal pairing. No case justifies human confirmation.
