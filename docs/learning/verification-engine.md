# How to check one transcription without the answer

## Begin with two different tasks

Recognition guesses a transcription from pixels. Verification asks which observations support or contradict that guess. The PDF may contain original character codes and coordinates. These travel through a different path from the recognition model. Both paths share the source and the renderer. A bad crop can mislead both. In switching-3 the model saw two rows, and all the symbols in those rows agreed with the crop. The third row was outside it.

Phase 3 could compare two trees because a reference was supplied. Here we can traverse only the prediction tree. The second structure is a partial set of hypotheses inferred from source positions. It may have missing or ambiguous edges. Knowing when the comparison is undefined is part of the task.

## Evidence chain

Read `source_region.bind` and `inspect_record`. A SHA-256 digest identifies bytes. A trusted party must keep the expected receipt digest separately. Replacing data and its digest together defeats a self-reported identity check. Page number is one-based, page index zero-based. Pixel bounds use a top-left origin. Use the actual renderer mapping to recover PDF coordinates. Recompute the original crop and parse the supplied raw text. Any changed relationship must block the normal path. None of this can establish that a human entered the right formula.

## Three progressively richer data structures

1. A multiset counts occurrences. `Counter("aab")` differs from `Counter("ab")`, while `ab` and `ba` have identical counts. A histogram takes linear time in symbol count.
2. A sequence adds order. Sort source origins by x only after checking baseline compatibility. In `verification.alignment`, D(i,j) stores the best edit cost between prefixes of lengths i and j. Removing the last source symbol costs D(i−1,j)+1. Adding the last predicted symbol costs D(i,j−1)+1. Matching the pair costs D(i−1,j−1) plus zero for equality or one for a substitution. Pick the smallest. Initialize the empty boundaries with their lengths. Store predecessors for a trace and cap the number of optimum paths at two. Aligning xx with x has two equally good deletions. A single trace cannot decide which x was lost. Time and memory are O(nm) with 128 per side.
3. A graph stores relationships. Think of symbol IDs as vertices and shared roles as edges to a bar, row or base. For a over b, a horizontal rule and the relative boxes supply a proposed numerator and denominator. Candidate `\frac ba` reverses those edges. Traverse the candidate's ordered children, read their roles and compare the two role groups. A graph can describe partial evidence without claiming a complete expression tree. Sorting costs O(n log n), projection is linear in visited nodes apart from path strings, and bounded scans replace exhaustive graph search.

## Reason under uncertainty

Each check has a status and a reason. Absent evidence, contradictory evidence and positive agreement are different observations. A serious integrity failure cannot be offset by matching symbols. A tied order or clipped region blocks passing. This rule-based aggregation permits abstention. E-strict abstains more often than E. Neither returns a calibrated probability.

For the 136 supported final trials there were 68 incorrect and 68 correct candidates. E flagged 67 incorrect candidates and no correct ones. Its mismatch precision was 67/67 and recall 67/68. One other error went to review. All 68 correct candidates passed. Coverage was 68/136 and selective risk 0/68. False acceptance uses the denominator of all errors, while false mismatch uses all correct cases. An always-review policy intercepts every error and has zero coverage. Its risk is undefined. In the actual automatic pilot E did exactly that in workload terms.

A confidence interval estimates uncertainty under sampling assumptions. Resampling document families together avoids treating variants as independent. Here the range for supported recall was about 95.6–100%. A zero-width bootstrap range when no error was accepted cannot rule out unseen failures. These sources deliberately contain mutations, so even perfect precision here cannot be extrapolated to everyday prevalence.

## Try the experiment

After following [setup and replay](../research/phase4.md#replay), run

```sh
.venv/bin/python -m pytest -q tests/test_verification.py
.venv/bin/python - <<'PY'
import json
from pathlib import Path
report = json.loads(Path("outputs/phase4/recheck/00d5e476e7b42ad1.json").read_bytes())
print(report["methods"])
print(report["checks"]["spatial"])
for symbol in report["symbols"]:
    print(symbol["path"], symbol["value"])
PY
```

- Draw the edit grid for A−B versus A·B. Locate the substitution. Repeat for xx versus x.
- Compare the inventory and spatial results above. Find the native index for the numerator in the source observations.
- Open `outputs/phase4/inputs/blind.json` before any labels. Inspect the crops with a separate reviewer and record uncertainty. The manifest hides outcomes but is local, so keep the labels directory away from reviewers in a formal study.
- Check the `final_supported` and `B_pipeline` cohorts in the frozen results. Compute the number of required reviews under E and under inventory alone. Explain how a mismatch can be false on hidden text.
- Study provenance, multiset and sequence algorithms, layout graphs, experimental controls, leakage, clustered sampling and human factors. A reference supplied to the decision function, or tuning rules after seeing held-out failures, compromises a verification experiment. The duplicate-object correction illustrates why a follow-up replay is development evidence.
