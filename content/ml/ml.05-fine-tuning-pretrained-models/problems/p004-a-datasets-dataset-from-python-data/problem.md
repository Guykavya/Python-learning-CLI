# A `datasets.Dataset` from Python data

Chapter section 1.3. `datasets` keeps data in Arrow tables and gives you `map`, `shuffle`, `select` and `train_test_split`. Your data
does not have to come from the Hub: `Dataset.from_dict({"text": [...], "label": [...]})` builds a dataset from Python lists.

Write two functions (`from datasets import Dataset`; do **not** call `load_dataset`):

1. `make_splits(texts, labels, encode, test_size, seed)`: build a `Dataset` with columns `text` and `label`, add a column
   `input_ids` with **one batched `map`** (`batched=True`) that calls `encode(list_of_texts)` (it returns one list of ids per text),
   and split it with `train_test_split(test_size=test_size, seed=seed)`. Return the resulting `DatasetDict` (keys `"train"` and
   `"test"`).
2. `shuffled_subset(ds, n, seed)`: the first `n` rows **after a seeded shuffle** (`ds.shuffle(seed=seed).select(range(n))`). The
   chapter's Rotten Tomatoes file is sorted by label, and `select(range(n))` alone takes one class only.

This problem uses no torch, on purpose: `datasets` and torch together do not fit in the runner's 1 GiB memory limit.

## Example

```python
enc = lambda batch: [[len(w) for w in t.split()] for t in batch]          # a toy "tokeniser"
dd = make_splits(["a bb", "ccc", "dd e", "f"], [0, 1, 0, 1], enc, test_size=0.25, seed=0)
dd["train"].num_rows, dd["test"].num_rows         # (3, 1)
dd["train"].column_names                          # ['text', 'label', 'input_ids']
```
