# Detector comparison on identical pages

[Fixed rules](phase6a1-protocol.md) · [Machine results](phase6a1-results.json) · [Failure audit](phase6a1-failure-taxonomy.md)

Replayed all three shipped CPU methods on all 13 frozen one-page PDFs. No training. Baseline proposes whole operator lines as display and pads by ten pixels. Combined uses spatial and typographic evidence. Combined-v2 adds refinement. Both combined modes use adaptive crops. Earlier methods share code and are engineering controls, not independent published systems.

At 144 dpi match unpadded boxes by maximum cardinality at IoU ≥ .50 without class constraints. Baseline omits unpadded coordinates, so recover them by removing ten pixels after checking page edges. Six degenerate baseline proposals had no crop and count as unmatched predictions. Crop completeness requires full containment after padding. Padding differs by method, so this compares shipped crop policies. Containment rewards excess context too. IoU is the mean over matches only.

|Partition and method|Matches / predictions / references|Precision|Recall|F1|IoU|Contained|Seconds|
|---|---|---:|---:|---:|---:|---:|---:|
|All, operator lines|4 / 170 / 177|.024|.023|.023|.708|4/4|3.214|
|All, combined|35 / 146 / 177|.240|.198|.217|.826|20/35|3.300|
|All, combined-v2|38 / 161 / 177|.236|.215|.225|.830|21/38|3.247|
|Evaluation, operator lines|4 / 77 / 106|.052|.038|.044|.708|4/4|1.897|
|Evaluation, combined|20 / 85 / 106|.235|.189|.209|.811|10/20|1.963|
|Evaluation, combined-v2|23 / 84 / 106|.274|.217|.242|.820|11/23|2.149|

Exactly one timed CLI invocation per method per page, fixed order, including process startup and crop writes. Cumulative child high-water RSS reached 69,107,712 bytes. Do not sum repeated timings in category rows or interpret small speed differences as robust.

## Matching again within each class

Each cell gives matches / predictions / references, then F1 and complete crops. Precision divides by predictions and recall by references. With no inline proposals baseline inline precision is undefined.

|Method|Inline, all|Display, all|Inline, evaluation|Display, evaluation|
|---|---|---|---|---|
|Operator lines|0/0/155, .000, 0|4/170/22, .042, 4|0/0/94, .000, 0|4/77/12, .090, 4|
|Combined|15/47/155, .149, 12|4/99/22, .066, 1|10/32/94, .159, 7|4/53/12, .123, 1|
|Combined-v2|15/47/155, .149, 12|5/114/22, .074, 2|10/32/94, .159, 7|5/52/12, .156, 2|

At .25 / .50 / .75 the three methods respectively matched 6/4/1, 49/35/23 and 60/38/26 overall. Evaluation combined-v2 F1 had a document-bootstrap 95% interval of .139–.400. The three extra evaluation matches over combined give no strong evidence of a transferable advantage. Exact class metrics and overall intervals are in `detection.summary`. The records use n for references, m for predictions, lo and hi for sensitivity counts, overlap for the sum of matched IoUs.

## Why there is no external leaderboard comparison

Checked public repository instructions and dataset metadata, without training or running third-party code. No cleared, aligned set of published reference boxes and matching original PDF pages was established. No independently trusted transcription set was obtained. All numbers above use provisional DocProof annotations.

* [FormulaNet publication](https://doi.org/10.1109/ACCESS.2022.3202639) and [release instructions](https://github.com/felix-schmitt/FormulaNet) describe 46,672 pages. CC BY 4.0 project material does not clear every underlying arXiv work. Reconstructing the annotated geometry requires author sources and the specified TeX environment. The inspected test download was a Git LFS pointer. Compiling arbitrary source or substituting current PDFs would violate the execution boundary or break alignment.
* [OmniDocBench](https://huggingface.co/datasets/opendatalab/OmniDocBench) provides images and annotations and describes research-only use. The inspected release did not establish page-specific permissions and exact native PDF correspondence for a reproducible sample. Wrapping images in PDFs would discard the detector's native inputs. [Code terms](https://github.com/opendatalab/OmniDocBench) do not resolve page rights.
* [TFD-ICDAR](https://github.com/MaliParag/TFD-ICDAR2019) directs users to obtain PDFs separately and consult GTDB for derivative uses. The attempted source listing returned 404. No verified matching page bundle was obtained.
* [PDF-Extract-Kit](https://github.com/opendatalab/PDF-Extract-Kit) offers learned formula detection. Its separate model, dependencies and rights were not established in the locked CPU environment. No weights were fetched. Hardware impossibility was not demonstrated.

No published aggregate is a control under these matching and containment rules. The comparison is limited to the available local methods.
