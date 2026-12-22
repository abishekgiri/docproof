# Why a perfect interception rate can be useless

A detector finds candidate regions. OCR proposes notation. A verifier may flag, withhold or pass. Each step changes the population at risk. In [the external test](../research/phase6a.md), only 38 of 177 reference spans matched. The full verifier withheld all 38. It withheld every observed error but never identified one explicitly. The error rate among accepted cases is undefined because nobody entered that group.

## Independence and validity

A new PDF tests transfer to different page layouts. A reference is an independently prepared answer, such as a box and a transcription. Here one agent supplied those answers. A human reference requires independent reviewers, comparison and arbitration. Measure region agreement at fixed overlap, symbol and role agreement, raw agreement on severity and disagreement before consensus. Keep unresolved cases separate. A mistaken minus in our own frozen reference shows why.

Leakage occurs if an expected transcription influences recognition, if coordinates are smuggled into detection or if a developer tunes after seeing results and calls the rerun independent. A hash detects later byte changes. It cannot prove that nobody saw a label. Internal validity asks whether a measured difference came from the intervention. Equal tools help isolate the hints. External validity asks whether conclusions transfer to new institutions, publishers, readers and layouts. Two formula-free pages test false alarms but cannot represent all ordinary documents.

## Experimental design

A within-participant design gives each reviewer both conditions on different items. It removes some stable speed variation but risks learning and fatigue. A between-participant design gives each reviewer one condition, sacrificing pairing and requiring additional participants. Randomization breaks systematic allocation. Counterbalancing deliberately distributes task sets and order. It cannot erase memory effects. Practice on separate items and track periods.

A pilot discovers practical problems, duration and variability. Eight people doing 36 tasks remain eight reviewers. Repeated observations share people and expressions. Compare each person's time cost, then summarize paired effects. Resample people to describe uncertainty conditional on items. A confidence interval has a repeated-sampling interpretation under its design assumptions. It does not rescue a biased sample. Model item and participant effects for generalization.

A hypothetical reduction from 100 to 80 seconds per correct outcome is a 20% effect. Power is the probability of detecting a specified effect under a design. Use pilot variance and simulated recruitment scenarios before choosing a confirmatory sample. Noninferiority asks whether deterioration can be bounded below a pre-agreed tolerable loss. Failure to find a significant difference cannot establish it.

Automation bias occurs when someone follows an erroneous warning or assumes an unflagged equation is safe. Track both unnecessary edits and missed errors. Never label an assistive technology user's experience from a screenshot. Seek institutional guidance and voluntary informed consent before human research. Separate private records from reproducibility materials.

## Exercises from the project root

```sh
python3 -c 'import json
d=json.load(open("docs/research/phase6a-results.json"))
for arm,v in d["arms"].items():
 for method,x in v["comparisons"]["all"].items():
  print(arm,method,x["intercept"],x["recall"],x["risk"],x["coverage"])'
python3 -c 'import json
s=json.load(open("docs/research/phase6-assignments.json"))["slots"]
for k in list(s)[:4]:print(k,s[k][0],s[k][18])'
.venv/bin/python -m pytest -q tests/test_phase6.py
```

Explain why adding the 139 misses to the denominator changes the usefulness of 28 provisionally faithful predictions. Find the undefined risk. Identify the four sequences. Reproducibility means another analyst can trace inputs and repeat this arithmetic. It cannot substitute for an independent study.
