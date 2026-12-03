## Approach

Part 1 shows that commits outlive their names: the id is printed by `git branch -D` and kept in the reflog, and a
new branch at that id restores everything. Part 2 lets git do the binary search of chapter section 9 with a script
whose exit code answers good or bad; the script stays outside the repository so that every checked-out commit is
tested by the same test.

## Code

The commands are in the problem statement and in `answer.md`.

## Complexity

Bisect needs about `log2(n)` test runs for `n` candidate commits: 3 here, 10 for a thousand commits.

## Another way

For part 1, `git fsck --unreachable --no-reflogs` lists the lost commits even when the reflog has expired (as long
as `git gc` has not pruned them yet), and `git log --oneline --all --reflog` shows every commit any reflog
still names. For part 2, you can bisect by hand: `git bisect good` / `git bisect bad` after testing each commit
yourself, which is useful when the test needs a human (a UI that "looks wrong").
