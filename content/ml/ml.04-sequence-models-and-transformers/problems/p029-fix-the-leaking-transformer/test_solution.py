import math

import torch
import torch.nn.functional as F

from solution import GPT


def make(V=16, seed=0):
    torch.manual_seed(seed)
    return GPT(V, block_size=16, C=32, n_heads=2, n_layers=2)


def test_shapes_and_initial_loss():
    m = make(V=20)
    x = torch.randint(0, 20, (4, 16), generator=torch.Generator().manual_seed(0))
    logits = m(x)
    assert tuple(logits.shape) == (4, 16, 20), "logits must be (B, T, V)."
    loss = F.cross_entropy(logits[:, :-1].reshape(-1, 20), x[:, 1:].reshape(-1)).item()
    assert abs(loss - math.log(20)) < 0.15, f"initial loss {loss:.3f} should be about ln V = {math.log(20):.3f}."


def test_changing_future_tokens_does_not_change_earlier_outputs():
    m = make().eval()
    x = torch.randint(0, 16, (1, 16), generator=torch.Generator().manual_seed(1))
    x2 = x.clone()
    x2[0, 12:] = (x2[0, 12:] + 1) % 16
    with torch.no_grad():
        base, changed = m(x), m(x2)
    assert torch.allclose(base[0, :12], changed[0, :12], atol=1e-6), (
        "outputs at positions 0..11 changed when only tokens 12..15 changed: the model reads the future. Look at the attention mask.")
    assert not torch.allclose(base[0, 12:], changed[0, 12:]), "outputs from position 12 on should change."


def test_gradient_test_of_chapter_7_4():
    m = make().eval()
    x = torch.randint(0, 16, (1, 16), generator=torch.Generator().manual_seed(2))
    emb = m.tok(x).detach().requires_grad_(True)
    h = emb + m.pos(torch.arange(16))
    for blk in m.blocks:
        h = blk(h)
    m.head(m.ln_f(h))[0, 10].sum().backward()
    g = emb.grad[0].abs().sum(-1)
    assert g[11:].max().item() == 0.0, f"output 10 has gradient {g[11:].max().item():.2e} w.r.t. later inputs: it must be exactly 0."
    assert g[:11].min().item() > 0.0, "output 10 must depend on every input position 0..10."


def test_loss_on_random_tokens_stays_honest():
    V = 16
    m = make(V)
    opt = torch.optim.Adam(m.parameters(), lr=3e-3)
    g = torch.Generator().manual_seed(0)
    hist = []
    for _ in range(100):
        x = torch.randint(0, V, (16, 17), generator=g)
        loss = F.cross_entropy(m(x[:, :-1]).reshape(-1, V), x[:, 1:].reshape(-1))
        opt.zero_grad()
        loss.backward()
        opt.step()
        hist.append(loss.item())
    final = sum(hist[-10:]) / 10
    assert final > math.log(V) - 0.3, (
        f"loss {final:.3f} on uniformly random tokens, but nothing can beat ln 16 = {math.log(V):.3f}: the model sees its targets.")
