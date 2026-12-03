## Approach

Create the three versions on purpose so that one region is changed on both sides and one line on one side only.
Then read what git left behind: the file with markers, `git status`, and the index stages. Resolve by writing the
file as it should be (not by picking a side blindly), mark it resolved with `git add`, and commit.

## Code

The commands are in the problem statement, steps 1 to 6; the final file is in `answer.md`.

## Complexity

Not applicable.

## Another way

Resolve with `git checkout --theirs item.txt` (or `--ours`) when one side is entirely right, or use
`git mergetool` with an editor that shows the three versions. Setting `git config merge.conflictStyle diff3` before
the merge shows the base too, which makes it obvious that only `main` changed the title (chapter section 4.3).
