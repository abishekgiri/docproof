# Review bottlenecks · 106 natural OCR cases

One diagnostic pass on the 24 manual, 22 automatic and 60 new OCR records. Join by opaque report ID under outputs/phase4/recheck. The frozen policy is unchanged. Gate counts overlap. Using an exclusive diagnostic order of syntax, integrity, quality, completeness, scope, spatial, inventory and order, first concerns were syntax 46, completeness 26, quality 15, pass 10, scope 7, integrity 1, inventory 1. That order attributes one concern for triage only. Removing a gate would not imply acceptance.

## Ranked overlapping concerns

1. Scope unsupported on 54/106 after the correction (53 before). Complex formulas and styles can defeat reliable role inference. This overlaps parser failure.
2. Syntax unavailable on 46/106, consisting of 24 unsupported commands, 17 unsupported structures and five malformed strings. All but one came from new OCR. Inventory and geometry comparisons are unavailable there. Do not strip unsupported styles silently.
3. Completeness inconclusive on 43/106. Nearby content 35, clipped or contaminating glyphs 12, possible contamination 11, ambiguous boundary 11, partial objects two. No explicit POSSIBLE_TRUNCATION status. Independent prior crop annotation found incomplete containment in five B cases. Missing detections are outside this queue.
4. Spatial uncertainty on 33. Geometry mismatch on one. Ordered alignment inapplicable on 88 and no tied optimal alignment among applicable natural runs. Inapplicable order is expected on stacks. No blanket credit for missing checks.
5. Inventory disagreed on 23. Three order discrepancies. Across all check types, 23 distinct mismatch-bearing cases, 22 routed to review and one explicit mismatch. A discrepancy is not a proven error. Show it with the reason for withholding.
6. Quality inconclusive on 19 (18 originally), including 14 doubtful Unicode mappings, two nonpainting cases, one added coincident text object and one image overlap. No natural processing failures. The single masked source has incomplete provenance. Five historically faithful pairs with Phase 3 formatting differences are comparison artifacts, not a runtime reference signal.

## Case audit

Gates list all nonsatisfied applicable checks. A mismatch in a review row was subordinated to uncertainty. Last column gives the engineering rationale and suggested human inspection, without assuming a human would resolve it. An unsupported syntax concern justifies withholding until re-entry or escalation even with clear source glyphs. No manual truth supplied to the verifier.

|Case|Report ID|E decision|Gates|Mismatch|Evidence notes|Withhold and inspect|
|---|---|---|---|---|---|---|
|A chains-1|a7001535a6affd19|UNSUPPORTED_SOURCE|scope, spatial|—|—|Policy only, inspect roles|
|A chains-7|c3afc3e0a162e2a7|REVIEW_REQUIRED|completeness, inventory, quality, scope, spatial|inventory|uncertain mapping, unicode_error, nearby content|Yes, inspect glyph or layer|
|A energy-3|276d08216b7dd62c|REVIEW_REQUIRED|completeness, inventory, quality, scope, spatial|inventory|uncertain mapping, unicode_error, nearby content|Yes, inspect glyph or layer|
|A errata-4|2a2c62ee8c000216|REVIEW_REQUIRED|completeness, scope, spatial|—|nearby content|Yes, expand page context|
|A glossary-11|565c7a9ecc6e23f1|REVIEW_REQUIRED|completeness|—|nearby content|Yes, expand page context|
|A grid-4|5829df8e7c45f485|CHECKS_SATISFIED_WITHIN_SCOPE|—|—|—|No hold, inspect original|
|A lab-1|e0599e675d08691a|UNSUPPORTED_SOURCE|scope, spatial|—|—|Policy only, inspect roles|
|A lab-4|ca7b3ea9801437a1|REVIEW_REQUIRED|completeness, inventory, scope, spatial|inventory, spatial|partial object|Yes, expand page context|
|A lecture-2|3cb0fe4da2bbb732|REVIEW_REQUIRED|completeness|—|nearby content|Yes, expand page context|
|A lecture-5|740aa1a573575b51|REVIEW_REQUIRED|completeness, scope, spatial|—|nearby content|Yes, expand page context|
|A lecture-6|9e3e3df1bd223162|CHECKS_SATISFIED_WITHIN_SCOPE|—|—|—|No hold, inspect original|
|A matrix-3|5c2d8502fb5c18a1|REVIEW_REQUIRED|completeness, inventory, quality, scope, spatial|inventory|uncertain mapping, unicode_error, nearby content|Yes, inspect glyph or layer|
|A probability-1|b3d3edb4bf6458ec|REVIEW_REQUIRED|completeness|—|nearby content|Yes, expand page context|
|A quadrature-4|ea4a5162999177a2|REVIEW_REQUIRED|completeness, scope, spatial|—|nearby content|Yes, expand page context|
|A quadrature-6|931269ce1a291378|REVIEW_REQUIRED|completeness, inventory, quality, scope, spatial|inventory|uncertain mapping, unicode_error, nearby content|Yes, inspect glyph or layer|
|A quadrature-7|fa23e64cd6d4e423|REVIEW_REQUIRED|completeness, inventory, quality, scope, spatial|inventory|uncertain mapping, unicode_error, nearby content|Yes, inspect glyph or layer|
|A rational-1|a454284b77d208f6|REVIEW_REQUIRED|completeness, scope, spatial|—|nearby content|Yes, expand page context|
|A rational-2|8e4cab0282144054|REVIEW_REQUIRED|completeness, scope, spatial|—|nearby content|Yes, expand page context|
|A rational-3|cd8acf09633fbe4f|REVIEW_REQUIRED|completeness, inventory, scope, spatial|inventory|nearby content|Yes, expand page context|
|A register-1|302f92a8a0cc0166|REVIEW_REQUIRED|completeness, integrity, inventory, order|inventory, order|MASKED, clipped or contaminating character|Yes, check original mask|
|A switching-2|e53e006f67889ef7|REVIEW_REQUIRED|completeness, inventory, quality, scope, spatial|inventory|uncertain mapping, unicode_error, nearby content, format difference|Yes, inspect glyph or layer|
|A switching-3|b7108a4794401abe|REVIEW_REQUIRED|completeness, scope, spatial|—|nearby content|Yes, expand page context|
|A trig-1|208a103cdb2bf2e7|REVIEW_REQUIRED|completeness, scope|—|nearby content, format difference|Yes, expand page context|
|A trig-6|d21f1d446263782f|REVIEW_REQUIRED|completeness, inventory, quality, scope, spatial|inventory|uncertain mapping, unicode_error, nearby content|Yes, inspect glyph or layer|
|B chains-7|6442a796bd7b3403|REVIEW_REQUIRED|completeness, inventory, quality, scope, spatial|inventory|uncertain mapping, unicode_error, POSSIBLE_CONTAMINATION, clipped or contaminating character, nearby content|Yes, inspect glyph or layer|
|B energy-3|8caf628a947cc46e|REVIEW_REQUIRED|completeness, inventory, quality, scope, spatial|inventory|uncertain mapping, unicode_error, AMBIGUOUS_BOUNDARY, nearby content|Yes, inspect glyph or layer|
|B errata-4|60704d47f109839e|REVIEW_REQUIRED|completeness, scope, spatial|—|AMBIGUOUS_BOUNDARY, nearby content|Yes, expand page context|
|B grid-4|5c3a2b87bb410114|REVIEW_REQUIRED|completeness|—|AMBIGUOUS_BOUNDARY|Yes, expand page context|
|B lab-1|1d7f36e6678c8410|REVIEW_REQUIRED|completeness, scope, spatial|—|POSSIBLE_CONTAMINATION, clipped or contaminating character|Yes, expand page context|
|B lab-4|0d7c10989cb49c72|UNSUPPORTED_SOURCE|completeness, scope, syntax|—|POSSIBLE_CONTAMINATION, partial object, UNSUPPORTED_COMMAND|Yes, repair syntax|
|B lecture-2|7735f65b9fc734ec|REVIEW_REQUIRED|completeness|—|AMBIGUOUS_BOUNDARY, nearby content|Yes, expand page context|
|B lecture-5|3cfbc14ef5d2feef|REVIEW_REQUIRED|completeness, scope, spatial|—|AMBIGUOUS_BOUNDARY, nearby content|Yes, expand page context|
|B lecture-6|8fdfb2f429a7369c|REVIEW_REQUIRED|completeness|—|AMBIGUOUS_BOUNDARY|Yes, expand page context|
|B matrix-3|e8f801e52b042529|REVIEW_REQUIRED|completeness, inventory, quality, scope, spatial|inventory|uncertain mapping, unicode_error, POSSIBLE_CONTAMINATION, clipped or contaminating character, nearby content|Yes, inspect glyph or layer|
|B probability-1|653ab7f0ef184a93|REVIEW_REQUIRED|completeness|—|AMBIGUOUS_BOUNDARY, nearby content|Yes, expand page context|
|B quadrature-4|57f5432143181191|REVIEW_REQUIRED|completeness, scope, spatial|—|AMBIGUOUS_BOUNDARY, nearby content|Yes, expand page context|
|B quadrature-6|548171377f522489|REVIEW_REQUIRED|completeness, inventory, quality, scope, spatial|inventory|uncertain mapping, unicode_error, POSSIBLE_CONTAMINATION, clipped or contaminating character, nearby content|Yes, inspect glyph or layer|
|B quadrature-7|81868a9e4466c0c3|REVIEW_REQUIRED|completeness, inventory, quality, scope, spatial|inventory|uncertain mapping, unicode_error, POSSIBLE_CONTAMINATION, clipped or contaminating character, nearby content|Yes, inspect glyph or layer|
|B rational-1|7c5e6a8770a9b485|REVIEW_REQUIRED|completeness, inventory, scope, spatial|inventory|POSSIBLE_CONTAMINATION, clipped or contaminating character, nearby content|Yes, expand page context|
|B rational-2|f5a536012a2bc331|REVIEW_REQUIRED|completeness, inventory, scope, spatial|inventory|POSSIBLE_CONTAMINATION, clipped or contaminating character, nearby content|Yes, expand page context|
|B rational-3|3a836e24ed4362bf|REVIEW_REQUIRED|completeness, inventory, scope, spatial|inventory|POSSIBLE_CONTAMINATION, clipped or contaminating character, nearby content|Yes, expand page context|
|B register-1|7305eae258593607|REVIEW_REQUIRED|completeness, inventory, order|inventory, order|POSSIBLE_CONTAMINATION, clipped or contaminating character|Yes, expand page context|
|B switching-2|9a573ba17e2fd117|REVIEW_REQUIRED|completeness, inventory, quality, scope, spatial|inventory|uncertain mapping, unicode_error, AMBIGUOUS_BOUNDARY, nearby content, format difference|Yes, inspect glyph or layer|
|B switching-3|93bd19abbadfbd3a|REVIEW_REQUIRED|completeness, scope, spatial|—|AMBIGUOUS_BOUNDARY, nearby content|Yes, expand page context|
|B trig-1|804fcf6b22ee0bde|REVIEW_REQUIRED|completeness, scope|—|AMBIGUOUS_BOUNDARY, nearby content, format difference|Yes, expand page context|
|B trig-6|d0764e4097a377cf|REVIEW_REQUIRED|completeness, inventory, quality, scope, spatial|inventory|uncertain mapping, unicode_error, POSSIBLE_CONTAMINATION, clipped or contaminating character, nearby content, format difference|Yes, inspect glyph or layer|
|ocr 0|efc6e692c8d94fec|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 1|54f6f024b649af53|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 10|2f45c63fd58ad707|UNSUPPORTED_SOURCE|scope, syntax|—|MALFORMED_INPUT|Yes, repair syntax|
|ocr 11|091fcce4bbb16f3e|UNSUPPORTED_SOURCE|scope, syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 12|61a239eef51d1df7|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 13|1ed66ce46f3bd289|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 14|16d1228158b4e6f7|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 15|a8e9a36f24a03573|CHECKS_SATISFIED_WITHIN_SCOPE|—|—|—|No hold, inspect original|
|ocr 16|f9a5eddf886ba290|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 17|ac058e0ae424683c|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 18|244937ac6e481e20|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 19|1e0df1b87ea62244|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 2|977c17209e6f4b8a|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 20|def85ad22a779f6d|UNSUPPORTED_SOURCE|scope|—|—|Policy only, inspect roles|
|ocr 21|520595d05214fd5c|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 22|edb71c958864302a|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 23|1bed0fe5d36a6895|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 24|78ff91e6c6f6eac7|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 25|bb03cee537398f11|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 26|fb48588fa4f039dd|UNSUPPORTED_SOURCE|scope|—|—|Policy only, inspect roles|
|ocr 27|1139b8df473ee590|CHECKS_SATISFIED_WITHIN_SCOPE|—|—|—|No hold, inspect original|
|ocr 28|71c51cd8d6443606|CHECKS_SATISFIED_WITHIN_SCOPE|—|—|—|No hold, inspect original|
|ocr 29|21dc7e5c25a9861e|CHECKS_SATISFIED_WITHIN_SCOPE|—|—|—|No hold, inspect original|
|ocr 3|8051efc4e39f90df|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 30|b58df134ddb6bdd7|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 31|40a039919e498601|CHECKS_SATISFIED_WITHIN_SCOPE|—|—|—|No hold, inspect original|
|ocr 32|8900a077300003a4|UNSUPPORTED_SOURCE|scope|—|—|Policy only, inspect roles|
|ocr 33|8050f426e59f22e3|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 34|a43b84262f347d6a|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 35|76a15c4ccdce03a8|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 36|d703002e5a313135|UNSUPPORTED_SOURCE|scope, syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 37|0b2b3be0669db9b9|UNSUPPORTED_SOURCE|scope, syntax|—|MALFORMED_INPUT|Yes, repair syntax|
|ocr 38|d1a23a56ea1a4d98|UNSUPPORTED_SOURCE|scope, syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 39|bc070910df6f44b0|UNSUPPORTED_SOURCE|scope, syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 4|4fc4aa2081308637|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 40|3d6a476569e52120|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 41|2eebb92e1d906486|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 42|4e74b24fbfc45e65|UNSUPPORTED_SOURCE|scope, spatial|—|—|Policy only, inspect roles|
|ocr 43|f1d1170432f2db38|UNSUPPORTED_SOURCE|scope, syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 44|41f4433a4bca93c1|UNSUPPORTED_SOURCE|scope, syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 45|b9a481361c99a246|UNSUPPORTED_SOURCE|scope, syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 46|8ac3b7a8b0defbac|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 47|914173e0a3d60d5b|CHECKS_SATISFIED_WITHIN_SCOPE|—|—|—|No hold, inspect original|
|ocr 48|198d3117839d07ba|REVIEW_REQUIRED|inventory, quality, scope, spatial|inventory|duplicate origin, nonpainting or unknown, nonpainting_text, page ambiguity|Yes, inspect glyph or layer|
|ocr 49|efe62f15cc5c6137|UNSUPPORTED_SOURCE|quality, scope, syntax|—|coincident text object bounds, UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 5|237eeb7d1236632a|UNSUPPORTED_SOURCE|quality, scope, syntax|—|duplicate origin, nonpainting or unknown, nonpainting_text, page ambiguity, UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 50|af4fab4ba36158e8|UNSUPPORTED_SOURCE|quality, scope, syntax|—|image overlap, MALFORMED_INPUT|Yes, repair syntax|
|ocr 51|c1dbebafc5e51a88|UNSUPPORTED_SOURCE|scope, syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 52|bed183a8b1122420|UNSUPPORTED_SOURCE|completeness, syntax|—|clipped or contaminating character, MALFORMED_INPUT|Yes, repair syntax|
|ocr 53|cb6691ffbfad3747|UNSUPPORTED_SOURCE|quality, syntax|—|possible letter and digit confusion, UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 54|1d04749e89c01a5c|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 55|232445057771a4fe|CHECKS_SATISFIED_WITHIN_SCOPE|—|—|—|No hold, inspect original|
|ocr 56|435e8e931e864f2f|CHECKS_SATISFIED_WITHIN_SCOPE|—|—|—|No hold, inspect original|
|ocr 57|c074b973184a1e30|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_STRUCTURE|Yes, repair syntax|
|ocr 58|1cddd056a9382501|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 59|5b530fb9172d35f0|UNSUPPORTED_SOURCE|syntax|—|MALFORMED_INPUT|Yes, repair syntax|
|ocr 6|45091618e615e976|MISMATCH_DETECTED|inventory, order|inventory, order|—|Inspect missing values|
|ocr 7|64e8806c6b56d232|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 8|8636d9c79f362817|UNSUPPORTED_SOURCE|syntax|—|UNSUPPORTED_COMMAND|Yes, repair syntax|
|ocr 9|6029e29c1e342b51|UNSUPPORTED_SOURCE|scope|—|—|Policy only, inspect roles|
