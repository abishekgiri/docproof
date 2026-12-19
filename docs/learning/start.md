# First session · trace one command

From the project root follow the README setup, then try `.venv/bin/docproof --version`. Find project.scripts in pyproject.toml. The installer creates a launcher which imports main from the installed package. The src layout keeps the checkout separate from the installed copy. The version comes from installed metadata, so you only edit one value.

Run `.venv/bin/docproof verify` and immediately run `echo $?`. Expect 2. argparse writes usage errors to stderr, leaving stdout available for normal output. Unlike hand-parsing an argument list, this also supplies consistent help. Run `.venv/bin/python -m pytest -v` and match each case to an invocation. A subprocess test catches broken launchers that calling main directly would miss. Ruff checks code patterns and formatting. mypy checks type consistency. Neither demonstrates runtime correctness.

Next study bytes, exceptions, context managers and coordinate transforms. Sketch a page 800 pixels wide. A left edge at 0.25 starts at pixel 200. Rotate the page and ask which axis now determines that edge. This is why a future crop needs the page transform as well as four numbers.
