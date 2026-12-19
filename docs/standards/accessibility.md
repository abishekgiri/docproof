# Accessibility evaluation plan

## HTML review and reader output

Map both experiences separately to [WCAG 2.1](https://www.w3.org/TR/WCAG21/) A and AA, and target [WCAG 2.2](https://www.w3.org/TR/WCAG22/) AA including additional criteria. This sample checklist cannot establish conformance.

- 1.1.1, 1.3.1–2. Give evidence images purposeful alternatives. Identify uncertain transcription explicitly. Use language metadata, main landmark, nested headings, page and equation IDs, meaningful DOM sequence, captions and scoped header cells for results tables. Link complex headers explicitly.
- 1.4.1, 1.4.3, 1.4.10. Use text statuses, adequate contrast and zoom/reflow testing at 320 CSS pixels. Keep long math reachable without clipping.
- 2.1.1–2, 2.4.3, 2.4.7 and 2.2 addition 2.4.11. Tab and Shift-Tab through every action, operate with keyboard, escape dialogs, check visible unobscured focus and restoration. Check 2.5.8 target size and exceptions.
- 3.3.1–2, 4.1.2–3. Label correction fields and actions, link errors, announce save and review changes without moving focus unexpectedly.
- Use [MathML 3](https://www.w3.org/TR/MathML3/) as vocabulary and [MathML Core](https://www.w3.org/TR/mathml-core/) for browser-oriented implementation. Preserve structural children. Test native output before adding local [MathJax](https://docs.mathjax.org/en/latest/basic/accessibility.html). Avoid duplicate speech. A rendered fraction needs navigable numerator and denominator.

Follow [WAI evaluation](https://www.w3.org/WAI/test-evaluate/) with automated checks such as axe and manual review. Test VoiceOver/Safari and, when available, NVDA/Firefox or Chrome. Find equation by heading, read denominator, exponent and radical scope, identify uncertainty, correct or defer, export. Record OS, browser, AT version, settings, renderer, successes/attempts, time, errors and barriers. Retest fixes. Obtain ethics guidance and consent before participant studies. Minimize personal data and plan fair compensation.

## PDF and claims

PDF/UA concerns the PDF itself, including tagging, logical order and structure. [veraPDF](https://docs.verapdf.org/validation/) covers machine-checkable provisions. Human review of meaning and sequence remains necessary. HTML export cannot repair an input PDF. The blueprint's original DOJ link redirects. The [DOJ fact sheet](https://www.ada.gov/resources/2024-03-08-web-rule/) supports its WCAG 2.1 AA reference and 2027/2028 date distinction. Confirm applicability separately with the institution. No certification, compliance or AT compatibility is claimed.
