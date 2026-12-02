import torch


def save_checkpoint(path, model, opt, sched, gen, epoch):
    torch.save({"model": model.state_dict(), "optimizer": opt.state_dict(), "scheduler": sched.state_dict(),
                "generator": gen.get_state(), "torch_rng": torch.get_rng_state(), "epoch": int(epoch)}, path)


def load_checkpoint(path, model, opt, sched, gen):
    c = torch.load(path, weights_only=True)
    model.load_state_dict(c["model"])
    opt.load_state_dict(c["optimizer"])
    sched.load_state_dict(c["scheduler"])
    gen.set_state(c["generator"])
    torch.set_rng_state(c["torch_rng"])
    return int(c["epoch"])
