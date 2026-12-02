import torch
from torch.utils.data import DataLoader

from solution import pad_collate


def example():
    return [(torch.tensor([1.0, 2.0, 3.0]), 0), (torch.tensor([4.0]), 1), (torch.tensor([5.0, 6.0]), 1)]


def test_example():
    out = pad_collate(example())
    assert isinstance(out, tuple) and len(out) == 3, "return three things: (padded, lengths, labels)."
    padded, lengths, labels = out
    assert padded.tolist() == [[1.0, 2.0, 3.0], [4.0, 0.0, 0.0], [5.0, 6.0, 0.0]], (
        f"padded should be [[1,2,3],[4,0,0],[5,6,0]], got {padded.tolist()}: pad at the END with zeros, batch first (B, L_max).")
    assert lengths.tolist() == [3, 1, 2] and lengths.dtype == torch.long, (
        f"lengths should be long [3, 1, 2] in batch order, got {lengths.tolist()} ({lengths.dtype}).")
    assert labels.tolist() == [0, 1, 1] and labels.dtype == torch.long, f"labels should be long [0, 1, 1], got {labels.tolist()}."


def test_with_dataloader_and_order_kept():
    g = torch.Generator().manual_seed(0)
    lens = torch.randint(1, 9, (13,), generator=g).tolist()
    data = [(torch.randn(n, generator=g) + 5.0, i % 3) for i, n in enumerate(lens)]
    batches = list(DataLoader(data, batch_size=5, collate_fn=pad_collate))
    assert len(batches) == 3, "13 sequences in batches of 5 give 3 batches."
    start = 0
    for padded, lengths, labels in batches:
        chunk = data[start:start + len(lengths)]
        assert padded.shape == (len(chunk), max(len(s) for s, _ in chunk)), (
            f"a batch must be (B, longest sequence in THIS batch), got {tuple(padded.shape)}.")
        for i, (s, lab) in enumerate(chunk):
            n = len(s)
            assert lengths[i].item() == n, f"lengths[{i}] should be {n}: keep the batch order (no sorting by length)."
            assert torch.equal(padded[i, :n], s), "the start of each row must be the sequence itself, in order."
            assert (padded[i, n:] == 0).all(), "the padding after a sequence must be 0."
            assert labels[i].item() == lab, "labels must follow the batch order."
        start += len(lengths)


def test_all_same_length_and_single_item():
    padded, lengths, labels = pad_collate([(torch.ones(4), 2), (torch.zeros(4), 0)])
    assert padded.shape == (2, 4) and lengths.tolist() == [4, 4], "equal lengths need no padding: (2, 4) and lengths [4, 4]."
    padded, lengths, labels = pad_collate([(torch.tensor([7.0, 8.0]), 1)])
    assert padded.tolist() == [[7.0, 8.0]] and lengths.tolist() == [2] and labels.tolist() == [1], "a batch of one works too."
