## Walk-through

| round | words after the previous merge | best pair (count) | merge |
|---|---|---|---|
| 1 | h u g _ ×3, p u g _ ×2, p u n _ ×1 | `(u,g)` 5 and `(g,_)` 5 tie: `('u','g')` is larger | `u+g` |
| 2 | h ug _ ×3, p ug _ ×2, p u n _ | `(ug,_)` 5 | `ug+_` |
| 3 | h ug_ ×3, p ug_ ×2, p u n _ | `(h,ug_)` 3 | `h+ug_` |
| 4 | hug_ ×3, p ug_ ×2, p u n _ | `(p,ug_)` 2 | `p+ug_` |

Encoding `hug pun`: `hug_` becomes one token after merge 3; `pun_` has no merge that applies (`p`, `u`, `n` never merged with each other), so it stays `p u n _`. After **one** merge only (`u+g`): `hug_` becomes `h`, `ug`, `_` (3 tokens) and `pun_` is untouched (`p`, `u`, `n`, `_` = 4 tokens), so the count is 3 + 4 = **7**.

## The lesson

Merges are decided by frequency in the **training** text: `hug` and `pug` share `ug`, so the pair is learned; `pun` is rare and never gets its own merges, so it stays as characters. A tie such as round 1 must have a rule, or two implementations give different tokenizers.
