# Build: a character-level transformer writer

Chapter section 9, the project. Build a small, honest, end-to-end character-level language model as **one module**, `solution.py`
(the chapter calls it `charlm.py`). The tests are the chapter's tests of section 9.6, plus "overfit a 64-character text". The starter
holds `Config` and the names to fill in. Use only torch, NumPy and the standard library (no scikit-learn, SciPy or pandas: with torch
loaded they do not fit in the runner's memory cap).

**What the module must contain** (names and signatures are fixed by the tests):

1. `Config` (given): `block_size, n_layers, n_heads, width, steps, batch_size, lr, weight_decay, warmup, clip, seed`.
2. `CharVocab(chars)` with `itos`, `stoi`; `CharVocab.fit(text)` keeps the **sorted** distinct characters; `len()`; `encode(s)` is
   **strict**: unknown characters raise `ValueError` with a message containing `not in the vocabulary`; `decode(ids)`.
3. `GPT(vocab_size, cfg)`: token and position embeddings (`self.tok`, `self.pos`), `cfg.n_layers` pre-norm blocks
   (`x + attn(ln1(x))`, `x + mlp(ln2(x))`, MLP `C → 4C → GELU → C`) with **causal** multi-head attention that supports a KV cache
   (problem 32), a final `LayerNorm`, and `self.head = nn.Linear(C, V, bias=False)` **tied** to `self.tok.weight`. Initialise like the
   chapter (normal, std 0.02, zero biases; the residual projections `proj.weight` and `mlp.2.weight` with std `0.02 / √(2 L)`), so the
   initial loss is about `ln V`. `new_caches()` returns one `{"k": None, "v": None}` per block. `forward(idx, caches=None)` raises
   `ValueError` when cached + new positions exceed `block_size`.
4. `seed_everything(seed)` (Python, NumPy, torch); `get_batch(data, B, T, gen)` (problem 9); `eval_loss(model, data, T, B=64,
   n_batches=40, seed=123)`.
5. `make_optimizer(model, cfg)`: AdamW with **two parameter groups**: weight decay `cfg.weight_decay` on parameters with `dim() >= 2`,
   0 on the others.
6. `train(model, train_data, val_data, cfg, log_every=0)`: `seed_everything(cfg.seed)`, a generator seeded with `cfg.seed` for the
   batches, `cfg.steps` steps of batch `cfg.batch_size` and length `cfg.block_size`, learning rate multiplied by
   `min(1, (s + 1) / warmup) · (0.1 + 0.9 · 0.5 · (1 + cos(π s / steps)))` (warm-up then cosine to 10%) via `LambdaLR`, gradient
   clipping at `cfg.clip`. Return the list of training losses (floats).
7. `next_token_probs(logits, temperature=1.0, top_k=None, top_p=None)` (problem 30; `ValueError` for `temperature <= 0`).
8. `generate(model, prompt_ids, n_new, greedy=False, temperature=1.0, top_k=None, top_p=None, seed=0, use_cache=True)`: returns prompt +
   `n_new` ids; `ValueError` for an empty prompt, and, with the cache, when prompt + new tokens exceed `block_size`; without the cache
   the window slides (problem 34). Cached and uncached generation give the same tokens.
9. `save_artifact(path, model, vocab, cfg)`: one `torch.save` of `{"state_dict", "chars", "config"}` (the config as a dict).
   `Writer(path)` loads it with `torch.load(path, weights_only=True)`, rebuilds vocabulary, config and model (in eval mode) and
   `write(prompt, n_chars=100, **kw)` returns the decoded prompt + generated text.

## Example

```python
vocab = CharVocab.fit("hello world")
vocab.itos                                    # [' ', 'd', 'e', 'h', 'l', 'o', 'r', 'w']
cfg = Config(block_size=16, n_layers=2, n_heads=2, width=32, steps=300, batch_size=16, seed=0)
seed_everything(0)
m = GPT(len(vocab), cfg)
sum(p.numel() for p in m.parameters())        # 26240
text = "the quick brown fox jumps over the lazy dog. pack my box with fi"   # 64 characters
# train(m, ids, ids, cfg) on this text ends with a loss of about 0.08 (measured on seeds 0, 1, 2: 0.078, 0.078, 0.081)
```
