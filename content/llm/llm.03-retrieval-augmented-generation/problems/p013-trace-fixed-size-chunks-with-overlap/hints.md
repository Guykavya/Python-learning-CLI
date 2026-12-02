## Hint 1

Write the start positions: they grow by `size − overlap` (7 in the first call). A chunk is `text[start:start + size]`. The loop stops right after a chunk that reaches the end (`start + size >= len(text)`).

## Hint 2

First call: starts 0, 7, 14, 21 (21 + 10 ≥ 26). Second call: starts 0 and 10 (10 + 10 ≥ 20, stop). Third call: one chunk, because 0 + 10 ≥ 3.
