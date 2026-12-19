# From PDF bytes to page evidence

A PDF contains numbered objects. A page points to resources and instructions for drawing. A text instruction can select a font, place a glyph and move the cursor. A glyph is a visible shape. A text layer can map that shape back to a character, sometimes incorrectly. Superscripts may simply be smaller glyphs placed higher on the page. A scan can have a hidden OCR layer. Counting characters alone cannot tell you what the reader sees.

A vector curve or line can be redrawn at different resolutions. A raster image stores sampled pixels. Rendering combines these with glyphs into a single bitmap. A fraction bar drawn as a line could be missing from extracted text. This is why future verification needs a reference to the source pixels.

## Try one coordinate

The fixture is 420 by 660 standard points. One point is 1/72 inch. At 144 dots per inch the nominal scale is two pixels per point. PDF x increases rightward and y upward. A raster starts at top left with y increasing downward. On the unrotated fixture the first baseline starts at (76,540), mapping to (152,240). Check the first box in outputs/fixtures/overlay.png.

The media box describes the physical page and the crop box selects a visible portion. For the cropped example subtract (40,60) from (60,110) to get (20,50). At 72 DPI the unrotated 340 by 550 display puts it at (20,500). With 90 degrees clockwise it lands at (50,20). A vertical flip alone would fail. PDFium supplies the forward and inverse transforms. Round trips lose fractions of a pixel. Nonstandard PDF UserUnit multipliers are unavailable through this API, so the DPI is nominal. PNG resolution metadata also rounds to integer pixels per metre.

## Identity and trust

A filename can stay the same while a minus sign changes. SHA-256 gives the exact source bytes a stable identifier. A rewrite of identical-looking content can change that identifier. A hash alone establishes neither authenticity nor correctness. Keep the PDF digest, page number, transform and PNG digest together so another reviewer can trace a future finding.

pypdfium2 connects Python to native PDFium, which parses objects and rasterizes pages. Pillow encodes PNG. A valid-looking file can still consume excessive resources or trigger parser defects. See [the boundary and schema](../architecture/prototype.md) before increasing limits. Run `.venv/bin/python -m pytest -v -k transform` from the root to trace the twelve geometry cases.

## Fixture provenance

The project created all twelve synthetic inputs locally from the five supplied expressions and synthetic failure cases. No third-party document content. The project has assigned no external distribution license. Keep them for internal testing pending a licensing decision. ReportLab invariant mode fixes generation metadata. The script records baseline positions and expected rectangles in PDF units. Standard PDF Helvetica, Helvetica-Bold and Symbol are referenced by name without embedding or distributing font programs. Renderer substitution can change metrics across platforms. The password is public test data and the encrypted case tests rejection only.

From the repository root run `.venv/bin/python -m scripts.fixtures` in a fresh checkout. Files are ignored under outputs/fixtures. The multi-page case changes its header on each page. The crop and rotated cases share the same visible source area. Two overlays show manually defined regions, without any recognition algorithm.
