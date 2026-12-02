## Walk-through

Words (each seen once): `hug`, ` hug`, ` pug`, ` pun`, ` bun`, ` hugs`.

**Merge 1.** Pair counts: `(u,g)` 4 (hug, hug, pug, hugs), `(h,u)` 3, `( ,h)` 2, `( ,p)` 2, `(p,u)` 2, `(u,n)` 2, and five pairs seen once.
`('u', 'g')` wins with 4.

**Merge 2.** Words now: `(h,ug)`, `( ,h,ug)`, `( ,p,ug)`, `( ,p,u,n)`, `( ,b,u,n)`, `( ,h,ug,s)`. Counts: `(h,ug)` 3, `( ,h)` 2,
`( ,p)` 2, `(u,n)` 2, the rest 1. `('h', 'ug')` wins with 3.

**Merge 3.** Words: `(hug)`, `( ,hug)`, `( ,p,ug)`, `( ,p,u,n)`, `( ,b,u,n)`, `( ,hug,s)`. Counts: `( ,hug)` 2, `( ,p)` 2, `(u,n)` 2, the
rest 1. A three-way tie; the key `(2, pair)` is largest for the pair with the largest first symbol: `"u" > " "`, so `('u', 'n')` wins.

**Vocabulary.** The distinct characters are ` `, `b`, `g`, `h`, `n`, `p`, `s`, `u` (8), plus 3 merged symbols: 11.

**Encoding** applies merges by their rank (order learned), not by frequency in the new word:

| word | start | step | result |
|---|---|---|---|
| ` hugs` | ` ,h,u,g,s` | `(u,g)` rank 0, then `(h,ug)` rank 1 | `[' ', 'hug', 's']` (`( ,hug)` was never learned) |
| ` bun` | ` ,b,u,n` | `(u,n)` rank 2 | `[' ', 'b', 'un']` |
| `puns` | `p,u,n,s` | `(u,n)` rank 2 | `['p', 'un', 's']` |

## The lesson

BPE is greedy counting, nothing more, and the output depends on the tie rule: two correct implementations with different tie rules
learn different vocabularies. That is why a tokeniser is shipped **with its merge list**: the model's ids only mean something together
with the exact tokeniser that produced them.
