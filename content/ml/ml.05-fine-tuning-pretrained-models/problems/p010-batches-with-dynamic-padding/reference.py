import numpy as np
import torch


def make_batch(ids, labels, idx, pad_id):
    """(x, m, y): pad to the longest sequence OF THIS BATCH with pad_id; m is 1 on real tokens; y None if labels is None."""
    seqs = [ids[i] for i in idx]
    L = max(map(len, seqs))
    x = torch.full((len(seqs), L), pad_id, dtype=torch.long)
    m = torch.zeros((len(seqs), L), dtype=torch.long)
    for j, s in enumerate(seqs):
        x[j, :len(s)] = torch.tensor(s)
        m[j, :len(s)] = 1
    y = None if labels is None else torch.tensor(np.asarray(labels)[list(idx)], dtype=torch.long)
    return x, m, y
