import torch
from torch.utils.data import DataLoader, TensorDataset

from solution import make_loader

DS = TensorDataset(torch.arange(50))


def epoch_order(loader):
    return torch.cat([b[0] for b in loader]).tolist()


def test_returns_a_dataloader_with_every_example_once():
    loader = make_loader(DS, 8, seed=0)
    assert isinstance(loader, DataLoader), "return a torch.utils.data.DataLoader."
    order = epoch_order(loader)
    assert sorted(order) == list(range(50)), "one epoch must serve every example exactly once."
    assert order != list(range(50)), "the order is 0, 1, 2, ...: pass shuffle=True."


def test_same_seed_same_orders_over_two_epochs():
    a, b = make_loader(DS, 8, seed=3), make_loader(DS, 8, seed=3)
    torch.manual_seed(123)
    a1, a2 = epoch_order(a), epoch_order(a)
    torch.manual_seed(999)
    b1, b2 = epoch_order(b), epoch_order(b)
    assert a1 == b1, (
        "two loaders with the same seed gave different first epochs (the global seed differed between them): "
        "pass generator=torch.Generator().manual_seed(seed).")
    assert a2 == b2, "the second epochs differ: create the generator once per loader and let the loader keep using it."
    assert a1 != a2, "epoch 1 and epoch 2 have the same order: do not reseed at every epoch; one generator gives a new order each time."


def test_different_seeds_differ():
    assert epoch_order(make_loader(DS, 8, 0)) != epoch_order(make_loader(DS, 8, 1)), "seeds 0 and 1 gave the same order: use the seed."


def test_batch_sizes_and_drop_last():
    sizes = [len(b[0]) for b in make_loader(DS, 8, 0)]
    assert sizes == [8] * 6 + [2], f"50 examples in batches of 8 give six full batches and one of 2, got {sizes}."
    sizes = [len(b[0]) for b in make_loader(DS, 8, 0, drop_last=True)]
    assert sizes == [8] * 6, f"drop_last=True drops the incomplete last batch: expected six batches of 8, got {sizes}."
    assert len(make_loader(DS, 8, 0, drop_last=True)) == 6, "len(loader) with drop_last should be 6."
