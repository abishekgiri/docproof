# Related work · evidence reviewed 22 December 2026 UTC

Revision dates below refer to the linked records. Live pages without a reliable date use retrieval date. Unless explicitly stated, a paper supplies no verified deployment license, accessible editing workflow or human performance benchmark for our use. Missing documentation means unknown.

|Source and date|Method, reported evidence and implication|
|---|---|
|[MathSeer software](https://www.cs.rit.edu/`dprl/mathseer/software.html), 2019–22 projects|SymbolScraper extends PDFBox and the 2021 pipeline finds and extracts formulas. MathDeck and Tangent address input, search and representations. Very close prior art for PDF-native regions. No comparable error-routing trial identified. Check each repository separately.|
|[UniMERNet](https://arxiv.org/abs/2404.15254), Sep 2024 revision|Context-aware encoder and optimized decoder for formula images. Million-example training corpus and heterogeneous tests, reported improvements in accuracy and speed. Provides recognition baselines, no proof of verification. Check individual code, data and weight terms.|
|[CDM](https://arxiv.org/abs/2409.03643), Mar 2025 revision|Rendered prediction and reference matched by visual glyphs and locations. Reports better human alignment than string measures. Strong offline comparator requiring reference material, with a rendering trust boundary.|
|[PA-CDM](https://arxiv.org/abs/2609.12917), Sep 2026 preprint|Adds positional hierarchy and divergence weighting for handwritten math. Reports rho .9535 on 990 judgments and a 1,340-pair stress suite. Especially close to role-sensitive scoring. Human correlation does not measure correction time.|
|[OCR-EDR](https://arxiv.org/abs/2609.03445), Dec 2026 revision|Joint image, prediction and re-rendering checks with localized repair. Reports 94.78% diagnosis accuracy on OCRErrBench. Closest direct challenge to originality. Different task, dataset and inference costs. No head-to-head evidence.|
|[Selective classification](https://arxiv.org/abs/1705.08500), 2017|Reject-option risk control demonstrated on image classification benchmarks. DocProof has discrete gates and no analogous calibrated guarantee. Empty acceptance leaves conditional risk undefined.|
|[OmniDocBench](https://github.com/opendatalab/OmniDocBench), CVPR 2025 project, live repository|Document layout and parsing across 1,651 pages and ten document types in the inspected release. Code Apache-2.0. Need separate release-specific annotation and underlying page clearance.|
|[FormulaNet](https://github.com/felix-schmitt/FormulaNet), live repository|46,672 arXiv pages and 13 classes. Detection labels can test missed regions but do not supply adjudicated OCR correctness. Repository CC BY 4.0 cannot settle individual paper copyright.|

## Accessibility and data boundaries

[MathML Core](https://www.w3.org/TR/mathml-core/) was a Candidate Recommendation Snapshot dated June 2025. Use its native layout subset with [MathCAT](https://daisy.github.io/MathCAT/) speech, braille and navigation tests. [Section 508 guidance](https://www.section508.gov/create/accessible-equations-formulas/) supports accessible equation delivery. [WAI user evaluation](https://www.w3.org/WAI/test-evaluate/involving-users/) and [WCAG-EM](https://www.w3.org/WAI/test-evaluate/conformance/wcag-em/) require attention to tasks, environments and evaluation scope. A valid tree can express an incorrect symbol.

[OpenStax](https://openstax.org/faq) describes noncommercial share-alike terms. Edition-specific exceptions and large volumes favor separate sampling later. [MIT OCW terms](https://ocw.mit.edu/pages/privacy-and-terms-of-use/) and the [Strang course](https://ocw.mit.edu/courses/18-06sc-linear-algebra-fall-2011/) support the local noncommercial educational sample. Preserve credits, changes and share-alike obligations. Recheck textbook-derived exercises and third-party artwork before any reuse. JOSS articles carry their own CC BY notices. Article rights do not license associated software. See the [individual URLs and credits](phase6-independent-dataset-manifest.json). No source republication, retraining or customer use.

## Remaining question

Native positions, spatial matching, editing, selective rejection and source comparisons all have precedents. A defensible question concerns incremental value of reproducible native evidence when predictions are fixed and a reference is unavailable at runtime. The observed lack of relevant mismatches weakens that hypothesis. A replication should compare with rendered alignment and strong visual review at equal task cost, then independently test location accuracy. No priority claim or systematic-review claim.
