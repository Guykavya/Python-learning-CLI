## Approach

Resuming is exact when the resumed process is in **the same state** as the uninterrupted one at the start of epoch 4. That state is
spread over six places: weights, optimiser moments, scheduler position, the shuffle generator, the global RNG (dropout) and the epoch.
Save all six, restore all six. The chapter's version (section 7.2) avoided the generators by seeding a new loader per epoch with
`1000 + ep`; here one generator runs across epochs, so its state must travel too.

## Code

```python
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
```

## Cost

The file is about 3× the model size with Adam (weights plus two moment tensors per parameter), plus a few kilobytes of RNG state.

## Another way

Make randomness a function of the epoch instead of saving it: `torch.Generator().manual_seed(base + ep)` per epoch for shuffling and
`torch.manual_seed(base + ep)` at the start of each epoch for dropout. Then only model, optimiser, scheduler and epoch need saving. Real
projects also save `random.getstate()` and `np.random.get_state()` if they use them, and on a GPU `torch.cuda.get_rng_state_all()`.
