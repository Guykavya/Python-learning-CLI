## Approach

**Merge.** `M` is added with parents `[E, D]` (first parent `E`, the branch we were on). The dict order is now
`A B C D E M`, so `show` prints `M` first. `main` points at `M`, `feature` still at `D`. The first-parent line
`M E B A` is "the history of `main`": `C` and `D` came in through the second parent. All six commits are reachable.

**Rebase.** The walk from `D` stops at `B`, the first commit `main` can reach, so `replay = ["D", "C"]`. Reversed,
`C` is copied first: `C'` with parent `E`, then `D'` with parent `C'`. Both branches move to `D'` (the label lists
them sorted: `feature, main`). The old `C` and `D` are still in the dict, printed without a label, but `main` cannot
reach them: five commits are on `main`, in one straight first-parent line `D' C' E B A`.

The difference in one sentence: the merge **keeps** the fork and adds one commit; the rebase **copies** the branch's
commits onto `main` and leaves the originals behind, unreachable (only the reflog would still know them).

## Code

Nothing to write for a trace. Run the program afterwards to check yourself.

## Complexity

The rebase computes `ancestors(main)` once per replayed commit: O(k * (V + E)) for `k` replayed commits. Computing
it once before the loop would make it O(V + E).

## Another way

Run both stories in a scratch repository (outside the course folders) and compare `git log --oneline --graph --all`
after `git merge feature` with the output after `git rebase main` and `git merge --ff-only feature`, as in chapter
sections 3.5 and 5.4. The ids differ, the shapes are the same.
