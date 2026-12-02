## Walk-through

| call | step | starts | chunks |
|---|---|---|---|
| 26 letters, 10, 3 | 7 | 0, 7, 14, 21 | abcdefghij, hijklmnopq, opqrstuvwx, vwxyz |
| 20 letters, 10, 0 | 10 | 0, 10 | abcdefghij, klmnopqrst |
| "abc", 10, 3 | 7 | 0 | abc |
| "abc", 3, 3 | 0 | | ValueError |

Shared letters in the first call: `hij`, `opq` and `vwx` (3 each, the overlap).

## The lesson

The stop rule (`start + size >= len(text)`) ends the loop after the chunk that reaches the end, so there is never an empty or a pure-overlap last chunk. Overlap must be smaller than the size, or the step would be zero (an endless loop) or negative. Fixed chunks are blind to words and sentences: real text gets cut in the middle of a fact (problem p017).
