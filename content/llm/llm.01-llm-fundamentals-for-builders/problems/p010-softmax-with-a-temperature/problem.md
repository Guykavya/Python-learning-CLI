# Softmax with a temperature

Chapter sections 4.1 and 4.2. A model gives a **score** (logit) to every token; the softmax turns the scores into probabilities. The **temperature** divides the scores first: a low temperature sharpens the distribution, a high one flattens it.

Write `softmax(scores, temperature=1.0)`: `scores` is a dict `{token: score}`, the result a dict `{token: probability}` with these rules:

- `p_i = exp(s_i / T) / Σ_j exp(s_j / T)`;
- it must be **numerically safe**: scores like `1000` must not overflow (subtract the maximum score before `exp`);
- `temperature == 0` means **greedy**: all the probability goes to the highest-scoring token (if several tokens tie for the maximum, they share it equally);
- `temperature < 0` raises `ValueError`; an empty `scores` raises `ValueError`.

## Example

```text
softmax({"a": 0.0, "b": ln 3})        -> {"a": 0.25, "b": 0.75}
softmax({"a": 0.0, "b": ln 3}, 2.0)   -> {"a": 0.366, "b": 0.634}   (flatter)
softmax({"a": 0.0, "b": ln 3}, 0)     -> {"a": 0.0, "b": 1.0}       (greedy)
```
