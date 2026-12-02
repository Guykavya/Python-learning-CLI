import torch

from solution import get_batch


def test_shapes_and_dtype():
    data = torch.arange(1000) % 37
    x, y = get_batch(data, 4, 16, torch.Generator().manual_seed(0))
    assert tuple(x.shape) == (4, 16) and tuple(y.shape) == (4, 16), f"x and y must be (B, T) = (4, 16), got {tuple(x.shape)}, {tuple(y.shape)}."
    assert x.dtype == torch.long and y.dtype == torch.long, "token ids stay torch.long."


def test_targets_are_the_inputs_shifted_by_one():
    data = torch.arange(500, 900)
    x, y = get_batch(data, 8, 10, torch.Generator().manual_seed(1))
    assert torch.equal(y[:, :-1], x[:, 1:]), "y[:, t] must equal x[:, t + 1]: the target is the NEXT token."
    assert torch.equal(y[:, -1], x[:, -1] + 1), "the last target is the token right after the window (here data is consecutive)."
    for row in x:
        assert torch.equal(row, torch.arange(int(row[0]), int(row[0]) + 10)), "each x row must be a contiguous slice of data."


def test_never_reads_past_the_end():
    T = 6
    data = torch.arange(T + 2)                                             # only start 0 is allowed by the chapter's bound
    x, y = get_batch(data, 5, T, torch.Generator().manual_seed(2))
    assert (x == torch.arange(T)).all() and (y == torch.arange(1, T + 1)).all(), (
        "with len(data) = T + 2 the only start the chapter's bound allows is 0: use randint(0, len(data) - T - 1, ...).")
    big = torch.arange(50)
    for s in range(20):
        _, yb = get_batch(big, 16, 9, torch.Generator().manual_seed(s))
        assert int(yb.max()) < 50, "an index past the end of data was read."


def test_same_generator_seed_same_batch_and_the_chapter_draw():
    data = torch.arange(100, 120)
    x1, y1 = get_batch(data, 2, 5, torch.Generator().manual_seed(0))
    x2, y2 = get_batch(data, 2, 5, torch.Generator().manual_seed(0))
    assert torch.equal(x1, x2) and torch.equal(y1, y2), "the same generator seed must give the same batch: pass generator=gen."
    ix = torch.randint(0, len(data) - 5 - 1, (2,), generator=torch.Generator().manual_seed(0))
    assert x1[:, 0].tolist() == (ix + 100).tolist(), "draw the starts with torch.randint(0, len(data) - T - 1, (B,), generator=gen)."
