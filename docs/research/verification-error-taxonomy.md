# Verification error register

IDs locate `outputs/phase4/inputs/<id>/source.pdf`, crop.png, receipt.json and `outputs/phase4/run/<id>.json` with the corresponding PNG. See [individual decisions](phase4-results.json) and [blind review](../../outputs/phase4/inputs/blind.json) after generating local files. Each archived report includes the original prediction, boxes, Unicode, IDs, model or manual origin, evidence and decision. Labels are author judgments. Causes below are hypotheses unless reproduced directly.

|Example and evaluation label|Evidence and frozen disposition|Likely cause and mitigation|
|---|---|---|
|302f92a8a0cc0166 and 7305eae258593607, incorrect A dot B|Native A minus B and part of a comma. Inventory and order mismatch. Both review.|The first mask cannot be regenerated from the source alone. Automatic crop contamination is possible. Inspect the operator in the page.|
|81868a9e4466c0c3, incorrect lower 1=0|Source has j, operator mapped unreliably, extra nearby content. Inventory mismatch, spatial inconclusive, review.|The OCR substitution is known. The cause could be resizing or clipping. Inspect the original limit.|
|ca7b3ea9801437a1, extra overline and text|Source radical over x+1, inventory and spatial mismatch, partial path, review.|Uncertain bar association. Check full radical and individual components.|
|0d7c10989cb49c72, incorrect boldmath radical|Grammar unsupported, boundary uncertain, unsupported.|A rejected prediction has no trusted structure. Transcribe manually.|
|93bd19abbadfbd3a, missing third row|Two rows agree inside the crop. Inventory alone passes an incorrect prediction. Neighboring content and ambiguous boundary trigger review.|Incomplete membership. Inspect above and below in the full page. No reconstruction.|
|11fada78813ebdad, moved parentheses|Same inventory, tied minimum alignment, review. The supported mutation missed explicit detection.|Multiple plausible edits. Check delimiter attachment manually.|
|198d3117839d07ba, faithful h+9|Nonpainting D adds a symbol. B and D falsely flag a mismatch. E reviews.|Hidden source content can corrupt inventories. Preserve visibility evidence.|
|7170865292600de5, correct k=2 control|v1 saw one run and passed. Object enumeration reveals duplicate text at identical bounds.|Unsafe quality pass despite correct string. Region 1.1 reviews. Offset overlays remain possible.|
|7a69a4e7309b141d, O versus zero|Native letter and predicted digit differ. Ambiguous glyph requires review.|Unicode identity does not resolve the author's intent. Inspect typography.|
|7cf65d75b38df6cd, incorrect 8−7|Crop cuts the right operand. Incomplete evidence routes to review.|Inspect original extent. A manually correct control can also require review.|
|9d1438e62ee03483, missing matrix column|Column deletion preserves row count. Spatial test inconclusive, unsupported.|Row counts alone cannot prove cell membership. Consider a validated column model.|
|00d5e476e7b42ad1, swapped fraction|Same symbol bag, opposite positions relative to bar. Explicit mismatch.|Good evidence on this isolated stack. A decorative rule can masquerade as a bar elsewhere.|
|Invalid receipt demonstration|Incorrect externally supplied digest, PROCESSING_FAILED.|Integrity issue first. Obtain a trustworthy receipt and recheck source identity.|

Other limitations include false group changes from normalization, ambiguous repeated-symbol alignment, unreliable mappings in large operators, vector-only minus signs, image-only content, and unnecessary review of correct complex notation. The two Phase 3 conservative differences remain recorded. There were no labeled incorrect primary passes and no primary false mismatch in the frozen experiment. A wrong but plausible Unicode map, hidden glyph in an unenumerated object, wrong script association or entire missing equation remains a possible false acceptance. No examples of those outcomes are invented. A timeout or budget violation is a processing failure and must stay visible.
