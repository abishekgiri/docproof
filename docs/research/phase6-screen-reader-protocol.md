# Access evidence and manual test card

## Measured

macOS 27.2.1 build 26B131, headless Chrome 159.0.8154.113, Playwright Core 1.66.1 and axe-core 4.14.1. All 13 historical states ran. No reported violations. [Computed colors](phase6-contrast.json) sampled visible direct text nodes and nearest opaque background using sRGB relative luminance. Review against [WCAG 2.1](https://www.w3.org/TR/WCAG21/) and [2.2](https://www.w3.org/TR/WCAG22/), 1.4.3 normal 4.5 to 1 and large 3 to 1, 1.4.11 meaningful nontext 3 to 1.

|Incomplete state|Element and actual foreground/background|Calculated ratio|
|---|---|---|
|baseline-corrected|MathML operator #152e32 on #ffffff|14.30|
|assisted|Warning strong #593900 on #fff0cd|9.25|
|assisted-error|Same warning|9.25|
|assisted-corrected|Warning and MathML operator|9.25 and 14.30|
|algebra-simulation|Inline operator on white|14.30|
|series-draft|msubsup and munderover operators on white|14.30|
|series-unresolved|Same two operators|14.30|

Computed text pairs exceed normal thresholds, including a minimum observed 6.94 for a link on the warning. This resolves the nominal color question only. Axe still lists incomplete nodes. No pixel-level study of antialiasing, forced colors or image contrast. No change to the frozen interface.

Keyboard Tab moved through page, kind, progress, machine, flag, filter, reset and the first three source links, each with 3px solid #8e36ab outline. The replay tested Tab and Enter on skip, Space disclosure, keyboard submissions, labeled invalid fields, focus return to status or alert, visible words independent of color, names, headings and fragment targets. Some focus was programmatic. No width overflow at 320 CSS pixels or 200% root text. [Additional 15-page scan](phase6-browser.json) covers all external drafts plus two exercise documents. Zero reported violations, broken fragment links or 320px document overflow. Twelve incomplete contrast results remain in these additional pages. True browser zoom, internal scroll, focus obscuration, continuous keyboard traversal, announcements and human comprehension remain pending. Relevant criteria include 1.3.1–2, 1.4.1/4/10, 2.1.1–2, 2.4.1/3/4/6/7/11, 3.3.1–2 and 4.1.2–3. No conformance claim.

## Manual procedure for the owner

VoiceOver was not running at the authorized process check. No interactive screen-reader driver, audio trial or Windows machine was used. Safari 27.2 with VoiceOver 10 and Chrome with VoiceOver are pending. Windows with NVDA and [MathCAT](https://github.com/nvdaaddons/MathCAT) on Firefox and Chrome also pending. Do not collect another person's results under this protocol without approval.

1. Open `outputs/phase6a/navigation/inline.html` in Safari. Start VoiceOver with Command+F5 or the Accessibility settings. Record language, verbosity, punctuation and math provider. Use Control+Option as VO unless customized. Use VO+U to select headings and VO+Right to read in order. [Apple commands](https://support.apple.com/en-euro/guide/voiceover/vo27972/mac).
2. Listen for the unresolved warning before the examples. For each expression try VO+Shift+Down to interact, navigate parts with VO+arrows and VO+Shift+Up to leave. Report any unavailable command. Can you resume at the next words? Use Tab and Enter for the linked source and return. Then repeat with display.html, Chrome and an actual partial draft.
3. Restate x, negative three plus five, y squared and subscript i. Enter numerator and denominator, then the inner denominator. Distinguish square root covering x plus one from cube root of x. Identify lower and upper bounds of the integral and summation, including the index. Navigate to the bottom-left matrix cell (3) and report row and column. Record unexpected flattening or missing signs.
4. On Windows confirm approved NVDA and add-on versions, press NVDA+Alt+M at math if supported, navigate components and exit with Escape. Record actual behavior. Repeat with braille if available. In the simulated editor verify errors, disclosure, explicit confirmation and review history with keyboard only. At 200% and 400% browser zoom check focus and full text.
5. Stop if blocked and record the exact point. Return settings to their original state. A successful render or tree snapshot is insufficient.

Copy one row per task into a private file. Pending until performed.

```text
build | OS | browser | reader/provider | voice/settings | zoom | page/example | action | expected relation | actual speech/braille | navigation result | comprehension | barrier severity | retest
```
