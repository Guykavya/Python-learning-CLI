import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from solution import load_checkpoint, save_checkpoint

_g = torch.Generator().manual_seed(42)
DS = TensorDataset(torch.randn(192, 16, generator=_g), torch.randint(0, 4, (192,), generator=_g))
LOSS = nn.CrossEntropyLoss()


def build(seed):
    torch.manual_seed(seed)
    model = nn.Sequential(nn.Linear(16, 32), nn.ReLU(), nn.Dropout(0.3), nn.Linear(32, 4))
    opt = torch.optim.AdamW(model.parameters(), lr=3e-3)
    sched = torch.optim.lr_scheduler.StepLR(opt, step_size=2, gamma=0.5)
    gen = torch.Generator().manual_seed(seed + 100)
    return model, opt, sched, gen


def train(model, opt, sched, gen, start, end):
    for ep in range(start, end):
        for xb, yb in DataLoader(DS, batch_size=32, shuffle=True, generator=gen):
            model.train(); opt.zero_grad(); LOSS(model(xb), yb).backward(); opt.step()
        sched.step()


def test_file_keys_and_weights_only(tmp_path):
    B = build(0)
    train(*B, 0, 1)
    path = tmp_path / "ckpt.pt"
    save_checkpoint(path, *B, epoch=1)
    c = torch.load(path, weights_only=True)
    want = {"model", "optimizer", "scheduler", "generator", "torch_rng", "epoch"}
    assert set(c) == want, f"the checkpoint must hold exactly {sorted(want)}; got {sorted(c)}. Missing pieces make resuming inexact."


def test_each_piece_restored(tmp_path):
    B = build(0)
    train(*B, 0, 3)
    path = tmp_path / "ckpt.pt"
    rng_at_save = torch.get_rng_state().clone()
    save_checkpoint(path, *B, epoch=3)
    C = build(123)
    torch.manual_seed(999)
    ep = load_checkpoint(path, *C)
    assert ep == 3 and isinstance(ep, int), f"load_checkpoint must return the saved epoch 3 as an int, got {ep!r}."
    for (n, a), b in zip(B[0].state_dict().items(), C[0].state_dict().values()):
        assert torch.equal(a, b), f"model weight {n} not restored: model.load_state_dict(c['model'])."
    sb, sc = B[1].state_dict()["state"], C[1].state_dict()["state"]
    assert len(sc) == len(sb) and all(torch.equal(sb[k]["exp_avg"], sc[k]["exp_avg"]) for k in sb), (
        "the optimiser's moving averages were not restored: opt.load_state_dict(c['optimizer']). Without them AdamW restarts cold.")
    assert C[2].last_epoch == 3 and abs(C[1].param_groups[0]["lr"] - B[1].param_groups[0]["lr"]) < 1e-12, (
        "the scheduler was not restored (its last_epoch should be 3 and the lr should match): sched.load_state_dict(c['scheduler']).")
    assert torch.equal(C[3].get_state(), B[3].get_state()), (
        "the data generator's state was not restored: gen.set_state(c['generator']). The later epochs would shuffle differently.")
    assert torch.equal(torch.get_rng_state(), rng_at_save), (
        "the global torch RNG state was not restored: torch.set_rng_state(c['torch_rng']). Dropout masks would differ.")


def test_resume_equals_uninterrupted_run(tmp_path):
    A = build(0)
    train(*A, 0, 6)
    B = build(0)
    train(*B, 0, 3)
    path = tmp_path / "ckpt.pt"
    save_checkpoint(path, *B, epoch=3)
    C = build(123)
    torch.manual_seed(7)
    ep = load_checkpoint(path, *C)
    train(*C, ep, 6)
    for (n, a), b in zip(A[0].named_parameters(), C[0].parameters()):
        assert torch.equal(a, b), (
            f"after resuming, {n} differs from the uninterrupted run (max diff {(a - b).abs().max().item():.2e}). Something that shapes "
            "the future was not saved or not restored: optimiser, scheduler, data generator or global RNG (dropout). "
            "(Exact on CPU with one thread; a difference near 1e-7 on another CPU would be arithmetic, not your code.)")
