# Fix the leaking transformer

Chapter sections 6.5, 7.4 and 9.6, and common trap 1. Your `solution.py` holds a small GPT (the chapter's, without the KV cache). A
colleague is delighted: on **uniformly random** tokens with `V = 16`, where no model can do better than `ln 16 = 2.77`, its training
loss falls to about 0.5 in 100 steps. That is not a good model; it is a bug. The model can see what it is asked to predict.

Find the bug and fix it. There is **one** wrong line; do not change anything else (names, sizes, initialisation).

The tests:

- **causality** (chapter 9.6): change the tokens from position 12 on; the outputs at positions 0 to 11 must not move, the later ones
  must;
- **gradients** (chapter 7.4): the output at position 10 must have gradient exactly 0 with respect to every input embedding after
  position 10, and non-zero for every position up to 10;
- **honest loss**: trained for 100 steps on fresh random tokens, the loss must stay near `ln 16` (measured: about 2.775 when fixed,
  about 0.52 with the bug);
- the initial loss is close to `ln V`, and the shapes are right.

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
torch.manual_seed(0)
m = GPT(16, block_size=16, C=32, n_heads=2, n_layers=2).eval()
x = torch.randint(0, 16, (1, 16))
x2 = x.clone(); x2[0, 12:] = (x2[0, 12:] + 1) % 16
torch.allclose(m(x)[0, :12], m(x2)[0, :12], atol=1e-6)     # must be True; it is False before the fix
```
