## Hint 1

In a batched `map`, your function receives a **dictionary of lists** (`batch["text"]` is a list of strings) and returns a dictionary
of new columns, each a list of the same length.

## Hint 2

`train_test_split` returns a `DatasetDict`; pass `seed=` so the split is reproducible. `shuffle(seed=...)` returns a new dataset; it
does not change `ds`.

## Hint 3

```text
ds = Dataset.from_dict({"text": list(texts), "label": list(labels)})
ds = ds.map(lambda b: {"input_ids": encode(b["text"])}, batched=True)
return ds.train_test_split(test_size=test_size, seed=seed)
```
