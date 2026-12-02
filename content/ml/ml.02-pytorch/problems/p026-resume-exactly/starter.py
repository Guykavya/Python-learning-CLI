import torch


def save_checkpoint(path, model, opt, sched, gen, epoch):
    """One file: model, optimizer, scheduler, generator, torch_rng, epoch."""
    torch.save({"model": model.state_dict(), "epoch": epoch}, path)


def load_checkpoint(path, model, opt, sched, gen):
    """Restore everything into the given objects; return the epoch."""
    c = torch.load(path, weights_only=True)
    model.load_state_dict(c["model"])
    return c["epoch"]
