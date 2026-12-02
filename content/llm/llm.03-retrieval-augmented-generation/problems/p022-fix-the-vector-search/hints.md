## Hint 1

Each symptom points at one line: "long chunks first" (how is similarity computed?), "best match never shown" (in which direction does `argsort` sort?), "fewer results than asked" (in which order do filtering and cutting to `k` happen?).

## Hint 2

Normalise both sides; replace filtered similarities with `-np.inf` **before** `np.argsort(-sims, kind="stable")[:k]`; drop non-finite entries at the end.
