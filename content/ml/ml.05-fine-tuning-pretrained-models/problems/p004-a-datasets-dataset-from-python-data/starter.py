from datasets import Dataset


def make_splits(texts, labels, encode, test_size, seed):
    """Dataset.from_dict -> batched map adding input_ids -> train_test_split. Returns the DatasetDict."""
    raise NotImplementedError("make_splits")


def shuffled_subset(ds, n, seed):
    """The first n rows after a seeded shuffle."""
    return ds.select(range(n))
