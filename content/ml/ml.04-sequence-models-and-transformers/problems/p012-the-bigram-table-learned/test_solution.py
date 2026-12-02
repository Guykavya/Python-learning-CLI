import pydoc_data.topics as _topics
import pytest
import torch
import torch.nn.functional as F

from solution import BigramLM, train_bigram

RAW = "\n\n".join(_topics.topics[k] for k in sorted(_topics.topics))
TEXT = RAW.encode("ascii", "ignore").decode("ascii")[:4000]
CHARS = sorted(set(TEXT))
V = len(CHARS)
DATA = torch.tensor([CHARS.index(c) for c in TEXT])


def counted_bigram_loss(data, V):
    counts = torch.zeros(V, V, dtype=torch.float64)
    counts.index_put_((data[:-1], data[1:]), torch.ones(len(data) - 1, dtype=torch.float64), accumulate=True)
    probs = counts / counts.sum(1, keepdim=True).clamp_min(1)
    return -torch.log(probs[data[:-1], data[1:]]).mean().item()


def test_model_shapes():
    m = BigramLM(7)
    assert tuple(m(torch.zeros(2, 5, dtype=torch.long)).shape) == (2, 5, 7), "logits for ids (B, T) must be (B, T, V)."
    assert sum(p.numel() for p in m.parameters()) == 49, "a bigram table has V x V parameters."


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_reaches_the_counted_bigram_loss(seed):
    model = train_bigram(DATA, V, seed=seed)
    with torch.no_grad():
        loss = F.cross_entropy(model(DATA[:-1]), DATA[1:]).item()
    best = counted_bigram_loss(DATA, V)
    assert loss > best - 1e-3, (
        f"loss {loss:.4f} is BELOW the best possible bigram loss {best:.4f}: the targets must be the NEXT tokens, data[1:].")
    assert loss < best + 0.02, (
        f"seed {seed}: loss {loss:.4f}, counted bigram loss {best:.4f}. Train full batch with Adam(lr=0.5) for 150 steps on "
        "inputs data[:-1] and targets data[1:], passing logits (not probabilities) to F.cross_entropy.")


def test_same_seed_same_model():
    a, b = train_bigram(DATA[:500], V, steps=5, seed=3), train_bigram(DATA[:500], V, steps=5, seed=3)
    assert torch.equal(a.table.weight, b.table.weight), "call torch.manual_seed(seed) before building the model."
