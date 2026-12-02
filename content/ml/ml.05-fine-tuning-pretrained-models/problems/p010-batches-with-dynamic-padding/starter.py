import numpy as np
import torch


def make_batch(ids, labels, idx, pad_id):
    """(x, m, y): pad to the longest sequence OF THIS BATCH with pad_id; m is 1 on real tokens; y None if labels is None."""
    raise NotImplementedError("make_batch")
