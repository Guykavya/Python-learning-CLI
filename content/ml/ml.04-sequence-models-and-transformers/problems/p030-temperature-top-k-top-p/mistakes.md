- **Temperature after the filters** (or not at all before top-p): with `temperature=0.5, top_p=0.6` on probabilities
  `[0.5, 0.3, 0.2]` the nucleus must be one token, not two.
- **`cumsum > top_p`** instead of `cumsum - p > top_p`: the token that crosses the threshold is dropped, and a small `top_p` drops
  *every* token, giving `nan` (chapter trap 11).
- **Zeroing probabilities without renormalising**: rows no longer sum to 1.
- **Forgetting `scatter`**: the filtered values stay in sorted order and land on the wrong tokens.
- **`temperature=0` dividing by zero**: `inf`/`nan` logits instead of a clear `ValueError`.
