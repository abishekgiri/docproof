# Accessibility checks · local engineering sample

macOS 27.2.1 (26B131). Chrome 159.0.8154.113 headless, Playwright Core 1.66.1, axe-core 4.14.1 default rules. The [observations](phase5-results.json) record per-page counts, incomplete rule IDs, overflow and MathML nodes. Local screenshots and main accessibility snapshots are under outputs/phase5/browser5, including narrow.png. Standalone conformance validation and live assistive technology sessions remain pending.

|Process|Observed|Open work|
|---|---|---|
|Register queue|Skip link via Tab and Enter, inventory filter returned one, headings and main exposed|Full backward traversal and focus visibility at browser zoom|
|Baseline and assisted detail, invalid and corrected states|Native disclosure by Space, button activation by Enter, rejected proposal, focused error or status after navigation, saved correction in both logs|Verify speech timing, verbosity, textarea navigation and announcements|
|Algebra draft and simulation|Five native math nodes each, internal targets resolved|Compare scripts and fraction with source by speech and braille|
|Series draft and unresolved|Five math nodes each, root warning retained|Check scope and matrix traversal|
|Register and bulletin partial drafts|One and zero math nodes respectively, no broken fragment links|Human assessment of missing and misordered content|

All 13 states had one main heading inside main. Default axe scans including names, labels, landmarks and contrast reported 380 passing rule instances across states and zero reported violations. Contrast was incomplete on baseline-corrected, assisted, assisted-error, assisted-corrected, algebra-simulation, series-draft and series-unresolved. Check all foreground/background pairs including focused controls, hover and warnings manually. No document-width overflow at 320 CSS pixels or with 200% root text at desktop width. These checks do not rule out internal clipping. No external page requests observed. Keyboard tests deliberately moved focus to some controls programmatically. They do not establish complete tab order.

Visual inspection of captures showed the operator mismatch and the separate numerator/limit layouts in the example pages. On the narrow view the warning and source stacked, with the minus visible but blurred and neighboring ink at the edge. The expanded image and crop remain visual evidence. Corrections included linking syntax errors to the field and promoting the operator hint. A preliminary run used a parent-installed axe 4.11.0 and had nine incomplete contrast results. The harness now loads the isolated modules explicitly. A race in counting disclosure openings was observed. The UI now observes the open attribute and the test waits for the browser event.

## Manual protocol · all AT outcomes pending

Safari 27.2 with VoiceOver 10 installed. No interactive screen-reader session or speech captured. Repeat with Chrome and VoiceOver, then Firefox and supported AT, Windows NVDA and braille where available. Firefox and Windows NVDA were unavailable here. For each combination record build numbers, math provider, speech language, verbosity, zoom, input method, task, expected and actual utterance, navigation steps, blockage, severity and retest result.

1. With consent to use the workstation, enable the screen reader and keyboard navigation. Open a simulation copy. Navigate by headings and landmarks, verify title and warning precede controls. Use the rotor or elements list to find the queue and region links.
2. Traverse forward and backward by Tab and Shift+Tab. Check skip target, filter labels, current selection, focus visibility, disclosure name and expanded state, escape from every element and return from source links. Test 200% and 400% browser zoom and forced colors.
3. Locate the original prediction and compare the spoken operator to the hint. Can the user distinguish observed text from inference and access the image content independently? Log missing nonvisual evidence as a barrier. Never guess an unreadable glyph.
4. Type an incomplete fraction. Check error announcement, offset, field association, retained text and focus. Repair, preview, propose, defer, reopen and confirm on simulation data only. Verify the new state, original and history are distinguishable without color.
5. Read algebra in order. Enter and leave inline math, resume the sentence, navigate base and exponent, base and subscript, numerator and denominator. Verify numbers stay associated with displayed equations.
6. Read series. Distinguish the incorrect radical extent from the source, identify both integral bounds, summation index and upper limit, navigate matrix rows and cells and the inner fraction. Ask the reader to restate grouping. Log each inaccessible relationship separately.
7. Check that partial drafts announce missing content, uncertainty, page links and the candidate appendix. Compare order with the supplied map and actual page. Record failures even if all automated checks passed.
