## Approach

Build, list both archives with the standard tools, check the metadata, then change the project on purpose to see what
the backend ships. The reading is the exercise: each listing shows which rule of section 5 you are looking at.

## Code

See the commands and the expected shapes in `answer.md`.

## Complexity

Not applicable.

## Another way

The chapter's section 5.3 shows a 15-line Python script (`zipfile` and `tarfile`) that prints the size of every file in
both archives. It gives the same information as the two commands, with sizes. `uv build --wheel` builds only the
wheel and `uv build --sdist` only the sdist.
