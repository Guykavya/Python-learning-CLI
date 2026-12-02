## Approach

`str.split()` without an argument splits on any run of whitespace and drops empty pieces, so `" ".join(t.lower().split())` is the
normal form. A set of normalised training texts makes each lookup constant time.

## Code

```python
def _norm(text):
    return " ".join(text.lower().split())


def count_overlap(train_texts, other_texts):
    seen = {_norm(t) for t in train_texts}
    return sum(_norm(t) in seen for t in other_texts)


def leaked_texts(train_texts, other_texts):
    seen = {_norm(t) for t in train_texts}
    return sorted({_norm(t) for t in other_texts} & seen)
```

## Complexity

`O(total characters)`: one pass over each list. A nested loop comparing every pair would be `O(n·m)` string comparisons, about
9 million for the chapter's 8,530 training and 1,066 test reviews, and it grows with the product of the sizes.

## Another way

Near-duplicates (one word changed, punctuation added) need a fuzzy method: compare sets of word 3-grams with Jaccard similarity,
or MinHash for large collections. Exact matching after normalisation is the first, cheap check.
