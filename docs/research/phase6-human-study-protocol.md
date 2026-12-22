# Reviewer feasibility protocol · draft 6A, closed to enrollment

## Audit

[Original design](human-review-study-protocol.md) and [generator](../../scripts/review_study.py) use authored research pages, not independent documents. Source IDs are distinct. Each set has 12 natural and six manipulated tasks. Frozen Boolean coding gives A 7 credited, 3 uncredited, 2 unknown and B 6 credited, 4 uncredited, 2 unknown. One uncredited case across the two sets is the [ambiguous radical](phase4-result-audit.md). Thus the natural pool has 13 credited, six known errors and five uncertain. All 12 mutations are errors. No synthetic correct controls. Overexposure to errors can inflate vigilance.

Each set has four line, four script, two frac and one each structure, algebra, operator, radical, fraction and matrix tasks. A also has root and integral. B also has cube and sum. Pairing is approximate. Multiple items can share a page and full-page viewing can reveal future items. Remove repeated expressions, variants and cross-task context leaks by visual audit before enrollment. If replacing any tasks, group by source page and variant family, rematch sets and freeze new IDs. Two independent transcribers and blinded arbitration are required before use. These development tasks can test logistics only. Obtain permission before using any new third-party material.

## Assignment

Use eight adults as a planning center (6–10 for feasibility). Recruit only after approval. Seek remediation specialists, document editors or STEM graduate students comfortable with math and LaTeX. Record broad expertise separately if approved. Report groups separately. Avoid direct supervisees. Different study for actual AT users.

[Schedules](phase6-assignments.json) generated from seed 62026, using existing pairs split by seed 508. P01–P12 are empty reservation slots. Use the first approved number in enrollment order without looking at outcomes. Each shuffled block of four covers A then B or B then A crossed with baseline first or assistance first. Shuffle within each period. Each item appears once per slot and twice in each condition per complete block. Unfinished blocks may be unbalanced. No adaptive reassignment.

Use new private copies of individual trial packages with their assigned condition. Never show the facilitator JSON or reference key. Each condition has identical crop, full page, raw prediction, editable text, preview, validation, notes and decisions. Assistance adds native findings, flags, highlights, notation and rechecks. One-item pages remove priority sorting as a confound. Mask condition from scorers, not reviewers. Use identical guidance and two separate practice items from the algebra and series demos. Exclude practice from analysis.

Plan two 18-task periods, break every six tasks and between periods, with the option of two visits. Budget 60–90 minutes total assuming roughly 90 seconds per item plus practice and breaks. Hard session cap 90 minutes. No burden estimate has been measured. At three minutes of unpaused work flag timeout and retain unfinished work. Do not rush participants. Provide accessible instructions, alternate input, adjustable text and scheduled breaks. Record period, build and approved deviations. Stop if barriers prevent meaningful participation.

## Local case report form

[Offline importer](../../scripts/pilot.py) supplements the unchanged browser. A facilitator must record timing and validation attempts, interruptions, exits and failures separately. The browser ledger counts input events and full-page opens on saved requests and estimates focused time with 30-second caps. It loses unsaved activity. Never assume an open tab equals engagement. Do not capture keystrokes, device IDs, medical info, screens or voice. Use the slot alias only. Keep notes free of identifiers.

Use one private JSON object with `simulation`, `slots` (all assigned IDs) and `events`. Each event contains exactly these fields.

- `slot`, `task`, `order` (one based), `condition` from the schedule and a Boolean `simulation` matching the file.
- `start_ms`, `end_ms` from a monotonic session clock at first task display and final action or stop. `paused_ms` records explicit interruptions. `active_ms` is the separate focused estimate. All integer milliseconds. Reconcile client and observer discrepancies before import. Flag missing clocks separately and retain the task as missing.
- Integer counts `interruptions`, `edits`, `inspections`, `validations`. A validation attempt includes failed and successful preview submissions. Record unsaved attempts on the facilitator sheet.
- `outcome` is confirmed, deferred, unresolved, abandoned, failure or timeout. Retain final ledger hash separately. One terminal record per assigned task.
- Independent Boolean or null `original`, `final` (faithful), `critical_remaining` and `localized` (reviewer identified the correct erroneous component). Require null finals for nonconfirmations. No machine-derived truth.

The importer checks schedule and schema, then writes a new summary. It does not authenticate a facilitator or measure interruptions on its own. Preserve consent and linkage separately. Collect optional workload on an approved accessible 1–7 scale plus a prompt asking which cue was helpful or misleading. Do not add free text to this event schema. See [ethics gate](ethics/README.md).
