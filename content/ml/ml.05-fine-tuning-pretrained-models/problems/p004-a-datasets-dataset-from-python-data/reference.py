from datasets import Dataset


def make_splits(texts, labels, encode, test_size, seed):
    """Dataset.from_dict -> batched map adding input_ids -> train_test_split. Returns the DatasetDict."""
    ds = Dataset.from_dict({"text": list(texts), "label": list(labels)})
    ds = ds.map(lambda batch: {"input_ids": encode(batch["text"])}, batched=True)
    return ds.train_test_split(test_size=test_size, seed=seed)


def shuffled_subset(ds, n, seed):
    """The first n rows after a seeded shuffle."""
    return ds.shuffle(seed=seed).select(range(n))
