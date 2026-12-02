## Hint 1

Write the three words with their counts: `hug_` (3), `pug_` (2), `pun_` (1). Count each pair weighted by those numbers: `(u,g)` occurs in `hug_` and `pug_`; `(g,_)` too. Which pairs reach the highest count?

## Hint 2

Round 1: `(u,g)` = 3 + 2 = 5 and `(g,_)` = 5 tie; the larger tuple is `('u','g')`. After merging, `hug_` = `h ug _`, `pug_` = `p ug _`, `pun_` = `p u n _`. Continue with the new counts.
