import torch
import torch.nn.functional as F
from torch import nn

from solution import grad_cam


class FlatHead(nn.Module):
    """features: a fixed 1x1 conv to 3 channels; head: Flatten -> Linear (gradients differ per position)."""
    def __init__(self, seed):
        super().__init__()
        g = torch.Generator().manual_seed(seed)
        self.features = nn.Conv2d(1, 3, 1, bias=False)
        self.head = nn.Sequential(nn.Flatten(), nn.Linear(3 * 2 * 2, 4))
        with torch.no_grad():
            self.features.weight.copy_(torch.tensor([1.0, -0.5, 2.0]).view(3, 1, 1, 1))
            self.head[1].weight.copy_(torch.randn(4, 12, generator=g))
            self.head[1].bias.copy_(torch.randn(4, generator=g))

    def forward(self, x):
        return self.head(self.features(x))


def expected_cam(model, x, c):
    """Grad-CAM written out by hand for FlatHead: d score_c / dA is the Linear row reshaped to (3, 2, 2)."""
    with torch.no_grad():
        A = model.features(x)[0]                                  # (3, 2, 2)
        G = model.head[1].weight[c].view(3, 2, 2)
        w = G.mean(dim=(1, 2))
        cam = torch.clamp((w[:, None, None] * A).sum(0), min=0)
        return (cam / cam.max() if cam.max() > 0 else cam), w


def test_exact_values_on_a_flatten_head():
    x = torch.tensor([[[[1.0, -2.0], [0.5, 3.0]]]])
    for seed in (0, 1, 2):
        m = FlatHead(seed)
        for c in range(4):
            want_cam, want_w = expected_cam(m, x, c)
            cam, got_c, w = grad_cam(m, x, c)
            assert got_c == c and isinstance(got_c, int), f"when c={c} is given, return it as an int; got {got_c!r}."
            assert tuple(cam.shape) == (2, 2), f"the heat map must have the feature maps' size (2, 2), got {tuple(cam.shape)}."
            assert torch.allclose(w, want_w, atol=1e-6), (
                f"channel weights should be the gradient averaged over the positions of each map: {want_w.tolist()}, got {w.tolist()}.")
            assert torch.allclose(cam, want_cam, atol=1e-6), (
                f"seed {seed}, class {c}: the heat map should be relu(sum_k w_k * A_k) / max = {want_cam.tolist()}, got {cam.tolist()}.")


def test_default_class_is_the_prediction_and_nothing_leaks():
    m, x = FlatHead(3), torch.tensor([[[[0.2, 1.0], [-1.0, 0.4]]]])
    with torch.no_grad():
        pred = int(m(x).argmax(1))
    cam, c, w = grad_cam(m, x)
    assert c == pred, f"with c=None use the predicted class {pred}, got {c}."
    assert not cam.requires_grad and not w.requires_grad, "return detached tensors (no graph)."
    assert all(p.grad is None or not p.grad.any() for p in m.parameters()), (
        "grad_cam left gradients on the model's parameters; use torch.autograd.grad or call model.zero_grad() afterwards.")


def test_normalised_and_all_zero_case():
    torch.manual_seed(0)
    m = nn.Module()
    m.features = nn.Sequential(nn.Conv2d(1, 4, 3, padding=1), nn.ReLU())
    m.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(4, 2))
    with torch.no_grad():
        m.head[2].weight[1] = -torch.ones(4)                 # class 1: every channel counts AGAINST it
        m.head[2].weight[0] = torch.ones(4)
    m.forward = lambda x: m.head(m.features(x))
    x = torch.rand(1, 1, 5, 5)
    cam0, _, _ = grad_cam(m, x, 0)
    assert cam0.min() >= 0 and abs(cam0.max().item() - 1.0) < 1e-6, "the heat map must be >= 0 with maximum exactly 1 after normalising."
    cam1, _, w1 = grad_cam(m, x, 1)
    assert (w1 < 0).all(), "with a GAP + Linear head the weights are W[c] / (h*w); here all negative."
    assert torch.equal(cam1, torch.zeros(5, 5)), (
        f"when every channel argues against the class, the ReLU leaves an all-zero map; return it as it is (no division by 0, no nan). Got {cam1.tolist()}.")


def test_eval_mode_inside():
    torch.manual_seed(1)
    m = nn.Module()
    m.features = nn.Sequential(nn.Conv2d(1, 4, 3, padding=1), nn.ReLU())
    m.head = nn.Sequential(nn.Flatten(), nn.Dropout(0.5), nn.Linear(4 * 16, 3))
    m.forward = lambda x: m.head(m.features(x))
    m.train()
    x = torch.randn(1, 1, 4, 4)
    a, _, _ = grad_cam(m, x, 2)
    b, _, _ = grad_cam(m, x, 2)
    assert torch.equal(a, b), "two calls gave different maps: put the model in eval mode (dropout off)."


# ---------- the synthetic quadrant task: the right answer is known ----------
def make_task(n, seed):
    """Noise images with a bright 2x2 square (class 1) or a bright 1x4 bar (class 0) inside one random quadrant."""
    g = torch.Generator().manual_seed(seed)
    X = 0.3 * torch.randn(n, 1, 8, 8, generator=g)
    y = torch.randint(0, 2, (n,), generator=g)
    q = torch.randint(0, 4, (n,), generator=g)
    off = torch.randint(0, 3, (n, 2), generator=g)
    for i in range(n):
        top, left = 4 * (q[i].item() // 2), 4 * (q[i].item() % 2)
        if y[i] == 1:
            r0, c0 = top + off[i, 0].item(), left + off[i, 1].item()
            X[i, 0, r0:r0 + 2, c0:c0 + 2] += 2.0
        else:
            row = top + torch.randint(0, 4, (1,), generator=g).item()
            X[i, 0, row, left:left + 4] += 2.0
    return X, y, q


class QuadNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(nn.Conv2d(1, 8, 3, padding=1), nn.ReLU(), nn.Conv2d(8, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2))
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(16, 2))

    def forward(self, x):
        return self.head(self.features(x))


def test_peak_lies_in_the_quadrant_of_the_square_three_seeds():
    for seed in (0, 1, 2):
        torch.manual_seed(seed)
        X, y, _ = make_task(1000, seed)
        Xt, yt, qt = make_task(200, seed + 100)
        m = QuadNet()
        opt = torch.optim.Adam(m.parameters(), lr=1e-2)
        g = torch.Generator().manual_seed(seed)
        m.train()
        for _ in range(150):
            idx = torch.randint(0, 1000, (64,), generator=g)
            opt.zero_grad()
            F.cross_entropy(m(X[idx]), y[idx]).backward()
            opt.step()
        hits = total = 0
        for i in range(200):
            if yt[i] != 1:
                continue
            cam, _, _ = grad_cam(m, Xt[i:i + 1], 1)
            assert tuple(cam.shape) == (4, 4), f"QuadNet's feature maps are 4x4, so the heat map must be (4, 4), got {tuple(cam.shape)}."
            r, col = divmod(int(cam.argmax()), 4)
            hits += (2 * (r // 2) + col // 2) == qt[i].item()
            total += 1
        rate = hits / total
        assert rate >= 0.8, (
            f"seed {seed}: the heat-map peak lay in the square's quadrant for only {rate:.0%} of {total} images (need 80%). Check the "
            "class you differentiate, the averaging over positions, and the ReLU.")
