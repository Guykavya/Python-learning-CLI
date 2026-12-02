- **`10000 ** (i / C)` with `i = 0, 1, 2, …`** instead of the even indices: the frequencies decay twice as fast; the test of `PE[1, 2]`
  fails (`sin(1 / 10000^(2/32))` = 0.5332 is expected).
- **Sine and cosine swapped**: `PE[0]` becomes `[1, 0, 1, 0, …]` instead of `[0, 1, 0, 1, …]`.
- **Concatenating** all sines then all cosines (`[sin…, cos…]`) instead of interleaving: a valid encoding, but not this one.
- **Integer division**: `torch.arange(T)` is an integer tensor; convert to float before dividing.
