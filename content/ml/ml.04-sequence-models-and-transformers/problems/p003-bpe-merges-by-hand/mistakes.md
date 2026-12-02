- **Counting pairs across words**, for example `g` at the end of `hug` with the space of ` hug`: pairs never cross word boundaries.
- **Treating `hug` and ` hug` as the same word.** The pre-tokeniser keeps the leading space, so they are different words with different
  pairs (`( ,h)` exists only in the second).
- **Not recounting after a merge.** Counts from before merge 1 are stale: `(h,u)` no longer exists once `u` and `g` are glued.
- **Breaking the tie by first appearance** (`( ,hug)` comes first in the text) instead of the chapter's rule: the larger pair wins.
- **Encoding by applying the most frequent pair first** instead of the earliest-learned merge.
