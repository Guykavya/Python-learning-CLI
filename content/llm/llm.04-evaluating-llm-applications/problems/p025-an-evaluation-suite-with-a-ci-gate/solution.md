## Approach

A gate in CI is a program with an exit status: 0 lets the pipeline continue, 1 stops it, and the printed text is the explanation a developer reads. The decision logic (statistics and hard limits) lives in the given library; the CLI only wires it together and implements the one human decision the library cannot make: **accepting a trade-off on purpose**, which must stay visible in the output.

## Code

See `reference.py` of this problem (the given library is about 300 lines; `main` is about 40).

## Cost

One evaluation run per command (about a second here).

## Another way

The chapter's `evalcli` has `run`, `compare` and `gate` commands. In a real pipeline, store the baseline run as a build artefact, update it only by a reviewed commit, run `check` on every pull request, and keep an `--accept` list in the repository, not on the command line, so that accepted trade-offs are reviewed like code.
