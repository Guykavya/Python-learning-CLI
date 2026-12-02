import time

import torch
from torch import nn

from solution import batch_predict


def model_with_dropout(seed=0):
    torch.manual_seed(seed)
    return nn.Sequential(nn.Linear(64, 64), nn.ReLU(), nn.Dropout(0.5), nn.Linear(64, 10))


def test_matches_row_by_row_and_eval_mode():
    m = model_with_dropout()
    X = torch.randn(300, 64)
    m.eval()
    with torch.no_grad():
        rows = torch.stack([m(X[i:i + 1]).argmax(1)[0] for i in range(300)])
    m.train()
    pred = batch_predict(m, X, batch_size=128)
    assert tuple(pred.shape) == (300,) and pred.dtype == torch.long, f"return a long tensor of shape (N,), got {tuple(pred.shape)} {pred.dtype}."
    assert not m.training, "batch_predict must put the model in eval mode (dropout off)."
    assert torch.equal(pred, rows), "batched predictions differ from row-by-row predictions in eval mode: argmax over dim 1 of each chunk, in order."
    assert not pred.requires_grad, "no graph should be recorded: use torch.no_grad()."


def test_chunk_count():
    m = model_with_dropout(1)
    calls = []
    h = m.register_forward_hook(lambda mod, inp, out: calls.append(inp[0].shape[0]))
    pred = batch_predict(m, torch.randn(10_000, 64))
    h.remove()
    assert len(pred) == 10_000, "one prediction per row."
    assert calls == [4096, 4096, 1808], (
        f"with batch_size=4096 expected 3 forward calls of 4096, 4096 and 1808 rows, got {len(calls)} calls "
        f"(first sizes {calls[:5]}). Slice X in chunks: X[i:i + batch_size] for i in range(0, N, batch_size).")
    calls.clear()
    h = m.register_forward_hook(lambda mod, inp, out: calls.append(inp[0].shape[0]))
    batch_predict(m, torch.randn(50, 64), batch_size=64)
    h.remove()
    assert calls == [50], f"50 rows with batch_size 64 is one call of 50 rows, got {calls}."


def test_much_faster_than_a_loop():
    m = model_with_dropout(2).eval()
    X = torch.randn(3000, 64)
    with torch.no_grad():
        m(X[:10])
        t0 = time.perf_counter()
        for i in range(3000):
            m(X[i:i + 1])
        t_loop = time.perf_counter() - t0
    t0 = time.perf_counter()
    batch_predict(m, X)
    t_vec = time.perf_counter() - t0
    assert t_vec < t_loop / 5, (
        f"batch_predict took {t_vec * 1000:.1f} ms; the row-by-row loop took {t_loop * 1000:.1f} ms. It must be at least 5x faster: "
        "send whole chunks through the model, never one row at a time.")
