import copy

import numpy as np
import torch

from solution import make_batch

IDS = [[2, 5, 3], [2, 5, 6, 7, 3], [2, 9, 3], [2, 8, 8, 8, 8, 8, 8, 3]]


def test_pads_to_batch_maximum_not_global():
    x, m, y = make_batch(IDS, [0, 1, 1, 0], [2, 0], pad_id=0)
    assert tuple(x.shape) == (2, 3), f"shape {tuple(x.shape)}: pad to the longest sequence IN THE BATCH (3), not of all ids (8)."
    assert x.tolist() == [[2, 9, 3], [2, 5, 3]], "rows must follow the order of idx."
    assert y.tolist() == [1, 0], "labels must follow the order of idx."


def test_padding_value_and_mask():
    x, m, _ = make_batch(IDS, None, [0, 1], pad_id=99)
    assert x.tolist() == [[2, 5, 3, 99, 99], [2, 5, 6, 7, 3]], "pad on the RIGHT with pad_id."
    assert m.tolist() == [[1, 1, 1, 0, 0], [1, 1, 1, 1, 1]], "the mask is 1 on real tokens and 0 on padding."


def test_dtypes_and_none_labels():
    x, m, y = make_batch(IDS, None, range(4), pad_id=0)
    assert y is None, "with labels=None return y = None (prediction time)."
    assert x.dtype == torch.long and m.dtype == torch.long, "x and m must be torch.long (embedding layers need integer ids)."
    assert tuple(x.shape) == (4, 8), "The batch must be padded to the longest sequence: shape (4, 8) means 4 items padded to length 8."


def test_numpy_inputs_and_no_mutation():
    ids = copy.deepcopy(IDS)
    x, m, y = make_batch(ids, np.array([0, 1, 1, 0]), np.array([3, 1]), pad_id=0)
    assert y.dtype == torch.long and y.tolist() == [0, 1], "labels may be a NumPy array and idx a NumPy array."
    assert ids == IDS, "make_batch must not change the id lists."
