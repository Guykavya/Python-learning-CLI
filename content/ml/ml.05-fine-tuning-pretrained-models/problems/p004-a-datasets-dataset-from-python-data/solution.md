## Approach

`from_dict` turns the lists into an Arrow table. A batched `map` hands the function up to 1,000 rows at a time, which is how a fast
tokeniser should be called. `train_test_split` shuffles with the seed and splits; the test part gets `ceil(n * test_size)` rows.

## Code

```python
from datasets import Dataset


def make_splits(texts, labels, encode, test_size, seed):
    ds = Dataset.from_dict({"text": list(texts), "label": list(labels)})
    ds = ds.map(lambda batch: {"input_ids": encode(batch["text"])}, batched=True)
    return ds.train_test_split(test_size=test_size, seed=seed)


def shuffled_subset(ds, n, seed):
    return ds.shuffle(seed=seed).select(range(n))
```

## Complexity

`O(n)` rows written once into Arrow; `encode` is called `ceil(n / 1000)` times instead of `n` times.

## Another way

`ds.train_test_split(..., stratify_by_column="label")` keeps the class shares equal in both parts, but it needs the label column to
be a `ClassLabel` feature (`ds.cast_column("label", ClassLabel(names=[...]))`).
