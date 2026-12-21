# Roadmap

Phase 3 reviewed. Phase 4 verification is ready for review. Accessible output remains proposed. Each subsequent phase requires review and explicit approval. Dates are decision points, never automatic transitions.

|Phase|Depends on|Evidence to review|
|---|---|---|
|0 Foundation|Blueprint|Local install, CLI and reproducible checks|
|1A Source evidence|0|Limits, identity, metadata, selected PNG and transform tests|
|1B Text and geometry|1A review|Text blocks, provisional classifications and 17 synthetic overlays|
|2A Candidate localization|1B review|Freeze region labels and measure missed, duplicate and spurious regions|
|2A.1 Robustness|2A review|Adaptive crop study complete. Automatic use failed the gate.|
|2B Restricted recognition|2A.1 review|24 labels, 46 CPU inferences, paired crop errors. Independent review pending.|
|3 Conversion|2|[56 pairs, 21 unsafe inputs, 10 layout checks, Chrome smoke](docs/research/phase3.md). Formatting goal missed.|
|4 Verification|3|[Source checks and selective routing](docs/research/phase4.md). No automatic-pilot workload reduction or calibration.|
|5 Accessible review export|4|HTML and JSON, explicit gaps, keyboard and assistive technology results|
|6 Evaluation|5|Day 90 held-out comparison at equal workload and documented failures|
|7 MVP|6 and demonstrated benefit|Months 4–6, approved accessible correction workflow, local API and storage if needed|
|8 Production preparation|7 and pilot authorization|Months 7–12, isolation, authorization, retention, security review, support costs and pilot evidence|

Narrow scope if alignment fails. If combined rules add no value, stop the verification claim and evaluate source-first conversion or evidence review alone. Delay a pilot for unresolved access barriers. Before expansion seek approved discovery across 10–15 interviews, recurring need at three organizations and a credible pilot path. Publication requires related-work review and rights-cleared reproducibility materials. Additional STEM domains need independent evaluation.
