# Why a saved proposal is a separate state

A human-in-the-loop system gives a person authority over a specific transition. Here a parser accepts both `A-B` and `A\cdot B`. Only comparison with the source reveals why one changes the problem. A person can also miss that difference. Independent adjudication measures the result.

The [store](../../src/docproof/review_store.py) models a state machine. Each item starts NOT_REVIEWED. Start records IN_REVIEW. A valid saved edit enters CORRECTION_PROPOSED. Confirm compares against the last saved version and chooses HUMAN_CONFIRMED or CORRECTED_AND_CONFIRMED. Defer and unresolved retain uncertainty. A new proposal supersedes confirmation. A machine pass has no transition to confirmed.

Immutable logical events store before and after values. A digest commits to each record and its parent. A separate prior pointer finds the history for one expression even if other items intervene. The schema records which rules produced the evidence. Replay detects accidental edits. An attacker who can replace all local files can rebuild this chain. Keep independent trusted pins.

## Exercise

```sh
p=.venv/bin/python
$p -c 'import json
for e in json.load(open("outputs/phase5/release/algebra/events.json"))["events"]:
 print(e["key"],e["action"],e["before"],e["raw"],e["status"],e["id"][:10])'
$p -m pytest -q tests/test_review.py -k "revisions or counterbalance"
$p -c 'from scripts.review_study import design,schedule
for order in (False,True): print(schedule(design(),order)[:3])'
```

Find the event that changes the operator and the one that accepts it. Why are their IDs different? The action and parent differ even though the final string is identical.

## Interaction and measurement

Prioritizing discrepancies can reduce search time. It can also make an unflagged error look safe. That is automation bias. A baseline with the same editing and keyboard controls separates the effect of evidence from interface convenience. Randomization distributes item differences. Counterbalancing changes which condition appears first so practice does not always favor the same one.

Suppose 10 items are assigned and eight confirmed, seven correctly. Accuracy among judged confirmations is 7/8. Correct output per assigned item is 7/10. If all tasks consumed 140 seconds, the cost is 20 seconds per correct output. These illustrative numbers are hypothetical. Explain why excluding difficult deferrals could make a slower system look faster.
