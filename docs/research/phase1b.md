# Text and layout development experiment · 19 December 2026

Can geometric grouping recover intended order when drawing order differs? We expected an improvement on simple columns and expected errors for displaced and rotated text. Compare the same candidate blocks ordered by first PDFium record against the geometric order. This isolates ordering from transcription. Neither sequence represents the PDF tag tree.

## Protocol

Run the README text example on Apple Silicon with CPython 3.12.7, DocProof 0.2.0, pypdfium2 5.15.2, PDFium 159.0.8149.0, Pillow 13.0.0 and ReportLab 4.5.1. See [the recorded observations](phase1b-results.json) for individual hashes, reference and observed strings, counts and latency. The run used one CLI invocation per page, default limits, 144 DPI, full JSON and an overlay. No sampling or random seed. The original math fixture and regenerated copy matched byte for byte.

These 17 one-page development fixtures are deterministic and self-authored. scripts/text_cases.py records manually specified text blocks, their order, classes and column regions separately from drawing commands. The math page and four related variants use the original formula rectangles plus a header region. Reference text represents intended linearized text, including displayed script characters as plain digits/letters and numerator and denominator on separate lines. Raster text is outside the extraction target. The mapping challenge intentionally asks for the encoded sequence, with visible D as the missing-map fallback. No second annotator or held-out sample. Rules were adjusted on this set following a misplaced footer and a separated subscript. Related pages repeat material.

## Observations

|Measure|Count|Interpretation|
|---|---:|---|
|Raw character error rate|95 / 735 = 12.93%|Total Levenshtein edits over reference code points. Replace CRLF with LF only for scoring and concatenate target blocks with LF|
|Raw word error rate|4 / 34 = 11.76%|Whitespace-token edit distance over reference words on simple, paragraphs and columns only|
|Native index round trips|783 / 783|Native inverse mapping returned the starting record for every index|
|Reported mapping errors|0 / 783|Explicit true flags only. Three records lacked a standalone scalar|
|Missing positive-area boxes|80 / 783 = 10.22%|All 80 generated records lacked usable ink boxes|
|Region containment|417 / 417|Nonspace character boxes fully inside assigned manual rectangles over all expected nonspace characters on six labeled pages. Requires exact block match. Coarse containment, not glyph IoU|
|Line matches|49 / 51 reference, 49 / 50 predicted|Per-page exact text multiset intersection, ignoring order|
|Block matches|44 / 47 reference, 44 / 47 predicted|Same criterion with internal LF retained|
|Order by first record|78 / 91 = 85.71%|Correctly ordered block pairs over all reference pairs|
|Geometric order|89 / 91 = 97.80%|Same denominator. Of 89 pairs with both exact labels, 89 were correctly ordered. Two unmatched pairs count as misses|
|Content labels|17 / 17|Exact match to provisional classes. 12 text-dominant, one each mixed, image, graphics, blank and uncertain|
|CLI elapsed time|Median 184.70 ms, range 181.54–350.58 ms|One observation per page including startup, extraction, overlay and file writing. No isolated throughput or peak RSS measurement|
|Evidence bytes|279,917|Sum of 17 full JSON files excluding PNGs, source files and the experiment log|

These are synthetic development measurements only. They cannot estimate generalization or mathematical correctness.

## Error taxonomy

- **Order displacement.** Columns lost 20 raw character edits and all four word edits. Pair agreement improved from 9/10 to 10/10 when the left column preceded the right. The 90-degree page contributed 52 edits and 10 of the 11 pair improvements. The 180-degree page contributed 13 edits from reordering within a line.
- **Encoding mismatch.** Three edits on mapping.pdf. A ligature expanded, a supplementary character occupied two records and a null mapping produced different range and bounded strings. HasUnicodeMapError did not flag this case.
- **Visibility mismatch.** Seven edits from the hidden word and separator. Nonpainting text remained in raw output. The page was marked uncertain.
- **Geometric omissions and fragmentation.** Individually rotated text retained character boxes but no line. The stacked fraction remained two separate blocks. Vector paths carry no character transcript. The label TEXT_DOMINANT does not establish full coverage.

Reviewed the 17 overlays together in review.png and examined the column page at full size. Original, crop and rotated page boxes tracked displayed text. Hidden records can outline apparently empty space. A raster label has no character outlines. The fraction rule is visible between separate candidates.

## Separate document observation

On the supplied blueprint, explicitly select page 13 with --max-pages 32 and --page 13. The normal default remains 20 pages. This produced 2,027 records, 41 lines, 12 blocks, 41 text objects and five vector objects. The overlay showed a section heading grouped with body text and right footer numbered before left footer. No hand-labeled truth or accuracy claim for this page. Its bytes and evidence stay outside the research dataset.
