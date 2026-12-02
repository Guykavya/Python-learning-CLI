# Different seeds, different pictures

Chapter sections 12.5 and 12.6. A colleague ran t-SNE on the chapter's three clusters several times and wants to put three claims on a slide.
The summaries are the chapter's real measurements. The program applies the chapter's rules for reading a t-SNE plot to each claim. Hand-trace
it and write **every line it prints**, in order, in `answer.txt`.

```python
runs = {
    "seed 0, perplexity 30": {"ratio": 0.26, "size_b_a": 1.56, "c_separate": True},
    "seed 1, perplexity 30": {"ratio": 0.24, "size_b_a": 1.65, "c_separate": True},
    "seed 2, perplexity 30": {"ratio": 0.24, "size_b_a": 1.70, "c_separate": True},
    "seed 0, perplexity 5":  {"ratio": 0.67, "size_b_a": 1.23, "c_separate": True},
}
claims = [
    ("C is a separate group", "neighbours", "c_separate"),
    ("B is about 1.6 times as wide as A", "size", "size_b_a"),
    ("A is about four times closer to B than to C", "distance", "ratio"),
]

def verdict(kind, values):
    if kind in ("size", "distance", "density"):
        return "do not read this from t-SNE"
    if all(values):
        return "supported (holds in every run)"
    return "not supported"

for text, kind, key in claims:
    values = [r[key] for r in runs.values()]
    print(f"{text}: {verdict(kind, values)}")
ratios = [r["ratio"] for r in runs.values()]
print(f"gap ratio across runs: {min(ratios)} to {max(ratios)}, true value 0.1")
print("runs that agree on the ratio within 0.05:", sum(abs(x - 0.25) <= 0.05 for x in ratios), "of", len(ratios))
```

## Example

A claim of kind `"density"` would print `...: do not read this from t-SNE`.

## After you answer

Three of the four runs agree that the ratio is about 0.25. Why is agreement between **seeds** not enough to trust a distance?
