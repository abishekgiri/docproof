# How to read a localization experiment

A detector proposes a rectangle around likely math. The rectangle on stacks.pdf contains a numerator, horizontal rule and denominator. Nothing in that output asserts how an expression should be spoken, parsed or transcribed.

## From source evidence to a region

Open the README example and compare source.pages[0].characters with pages[0].candidates. The first fraction uses records 22 and 25 plus path object 3. Two separate lines become one proposal because text sits above and below the thin path. An underline with no lower operand should fail this test. A table can still mimic it.

Feature engineering turns observations into reproducible inputs. A plus sign between letters, a smaller run displaced from a baseline, a font change and a Greek letter all supply different clues. Italics alone also occur in ordinary emphasis. A shifted small digit can be a script or footnote. Inspect terms to see what pushed a proposal over the threshold. A score of seven is a sum of rules, not a probability. Font, mapping and geometry gaps should survive in the evidence.

Group only when there is a relationship such as a common bar, aligned brackets or a continuation beginning with equality. Nearby separate formulas still need distinct IDs. Compare the paired examples against the nested fraction. When proposals nearly coincide the stronger one keeps a suppression note. The inferred box differs from the padded pixels sent for review.

## Why measure more than overlap?

Two equal 3 by 2 boxes offset by one unit horizontally intersect over 4 square units and cover 8 in union. IoU is 0.50. They match at 0.50 but fail at 0.75. Even a box covering 80% can lose a small exponent. Compare retained critical boxes, missing components and unrelated ink before using a crop.

One reference receives at most one prediction. If three predictions match only that reference, two are false positives. Our small evaluator uses a bit for each already-assigned label. For every prediction it compares skipping it with assigning an unused eligible reference. Keep the highest total IoU per mask and prefer more matched references at the end. This exact approach grows exponentially in label count and is restricted to 12 references per page.

Precision asks how many proposals matched. Recall asks how many labeled regions were found. F1 is their harmonic mean. A formula-free page can contribute false positives even though its individual recall is undefined. Localization and class correctness are counted separately.

## Protecting the comparison

Annotations come from drawing geometry. They are imperfect proxies for exact ink. Training or tuning on rotated copies of evaluation documents would leak their layout. Freeze whole families and measure once. An ablation removes a feature group while retaining other rules. In development, typography reduced false positives without increasing matched count over symbol spans. Geometry recovered structures. Neither observation establishes out-of-domain value.

Study scripts/math_cases.py, math_features.py, math_localization.py, math_crops.py and math_evaluation.py in that order. Try the known-answer tests with `.venv/bin/python -m pytest tests/test_math_evaluation.py -v`. Never tune against the reported held-out pages.
