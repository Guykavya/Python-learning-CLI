import pytest
from datasets import Dataset, DatasetDict

from solution import make_splits, shuffled_subset

TEXTS = [f"review number {i} " + ("great fun" if i % 2 else "dull and slow") for i in range(40)]
LABELS = [i % 2 for i in range(40)]


def make_encode(calls):
    def encode(batch):
        assert isinstance(batch, list), "encode must receive a LIST of texts: use map(..., batched=True)."
        calls.append(len(batch))
        return [[len(w) for w in t.split()] for t in batch]
    return encode


def test_splits_sizes_and_columns():
    calls = []
    dd = make_splits(TEXTS, LABELS, make_encode(calls), test_size=0.25, seed=0)
    assert isinstance(dd, DatasetDict) and set(dd) == {"train", "test"}, "return the DatasetDict of train_test_split."
    assert (dd["train"].num_rows, dd["test"].num_rows) == (30, 10), "test_size=0.25 of 40 rows gives 30 train and 10 test rows."
    assert set(dd["train"].column_names) == {"text", "label", "input_ids"}, "keep text and label and add an input_ids column."
    assert len(calls) < 40, f"encode was called {len(calls)} times for 40 texts: map must be batched (batched=True)."


def test_input_ids_belong_to_their_text():
    dd = make_splits(TEXTS, LABELS, make_encode([]), test_size=0.25, seed=0)
    for row in dd["train"]:
        assert row["input_ids"] == [len(w) for w in row["text"].split()], "input_ids must be encode() of the row's own text."
    assert sorted(list(dd["train"]["text"]) + list(dd["test"]["text"])) == sorted(TEXTS), "every text must end up in exactly one split."


def test_split_is_reproducible_and_depends_on_seed():
    a = list(make_splits(TEXTS, LABELS, make_encode([]), 0.25, seed=1)["test"]["text"])
    b = list(make_splits(TEXTS, LABELS, make_encode([]), 0.25, seed=1)["test"]["text"])
    c = list(make_splits(TEXTS, LABELS, make_encode([]), 0.25, seed=2)["test"]["text"])
    assert a == b, "the same seed must give the same split: pass seed= to train_test_split."
    assert a != c, "different seeds should give different splits."


def test_shuffled_subset_of_sorted_data_has_both_classes():
    ds = Dataset.from_dict({"text": [f"t{i}" for i in range(100)], "label": [0] * 50 + [1] * 50})   # sorted by label
    sub = shuffled_subset(ds, 20, seed=0)
    assert sub.num_rows == 20, "return exactly n rows."
    assert set(list(sub["label"])) == {0, 1}, "the data are sorted by label: shuffle(seed=...) BEFORE select(range(n))."
    assert list(sub["text"]) == list(shuffled_subset(ds, 20, seed=0)["text"]), "the subset must be reproducible for a given seed."
    assert list(ds["text"])[:3] == ["t0", "t1", "t2"], "do not change the original dataset."


def test_no_load_dataset_or_torch():
    import sys
    import solution
    src = open(solution.__file__, encoding="utf-8").read()
    assert "load_dataset" not in src, "build the dataset with Dataset.from_dict; load_dataset reads from the Hub or files."
    assert "torch" not in sys.modules, "this problem must not import torch (memory limit with datasets)."
