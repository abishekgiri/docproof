# Learning from a missed subscript

Imagine a physics diagram with a small subscript. The OCR returns a lowercase ell where the reader expects the digit one. The result parses. A browser can draw it. Its silhouette even looks close to the diagram. Which of those checks distinguishes the two symbols?

In DocProof case A89 none did. The visual distance was .110, low enough for visual acceptance. The region intersected an image and supplied no native glyphs. The combined rule deferred. The reference reading itself is provisional. A referral leaves the question open.

## Follow the evidence

1. **Region.** Determine whether the entire expression was selected. A good overlap can still cut off an exponent. Only 21 of 38 matched automatic crops enclosed their whole marked box.
2. **Recognition.** Preserve what the model produced. Different markup can be visually faithful. A small symbol change can also change meaning.
3. **Conversion.** Determine what the restricted grammar can represent. Of 17 provisionally critical natural errors, only one converted successfully. A visual checker running after conversion never saw the other 16.
4. **Alignment.** Place native PDF glyphs and predicted tokens in comparable coordinates. Check identities as well as positions. In a controlled plus-to-minus edit, ink distance changed only from .055 to .059. The identity comparison recorded one missing and one extra symbol.
5. **Decision.** Separate a specific warning, an acceptance and a request for review. Count incorrect acceptances. With zero acceptances the risk among accepted items is undefined.

## Two useful questions

**Did the image comparison add any detections?** Remove it and keep only the rule that flags an orphan script at the start. On the fixed evaluation sources that rule found the same three errors as the combined system. A useful component must earn credit through this comparison.

**Can we trust three warnings out of three?** They are encouraging examples of a syntax defect. They provide little information about unseen fonts, documents or subtler mistakes. Repeated formulas from a single source tend to share errors. Counting every formula as independent exaggerates the available evidence.

A screenshot does not say whether a blind reader can locate a fraction boundary, navigate the denominator or inspect a warning. No human accessibility outcome was measured. See the [case analysis](../research/phase6a1-failure-taxonomy.md) and [verification comparison](../research/source-grounded-verification.md).
