# Resume exactly

Chapter sections 7.2, 4.2 and 8.3. Stopping at epoch 3 and resuming must give **exactly** the weights of one uninterrupted run. That
needs every piece of state that affects the future:

| state | why |
|---|---|
| model `state_dict` | the weights |
| optimiser `state_dict` | Adam's moving averages and step counts |
| scheduler `state_dict` | where the learning-rate schedule is |
| the data `torch.Generator`'s state (`gen.get_state()`) | the shuffle order of every later epoch |
| the global torch RNG state (`torch.get_rng_state()`) | dropout masks |
| the epoch number | where to continue |

Write two functions:

1. `save_checkpoint(path, model, opt, sched, gen, epoch)`: save **one** file with `torch.save`, a dict with exactly the keys
   `"model"`, `"optimizer"`, `"scheduler"`, `"generator"`, `"torch_rng"`, `"epoch"`. It must load with `weights_only=True`.
2. `load_checkpoint(path, model, opt, sched, gen)`: restore all of it into the given (freshly built) objects, set the global RNG state
   with `torch.set_rng_state`, and return the epoch (an `int`).

## How the test uses them

```python
def train(model, opt, sched, gen, start, end):            # the test's own loop; dropout is ON in the model
    for ep in range(start, end):
        for xb, yb in DataLoader(ds, batch_size=32, shuffle=True, generator=gen):
            model.train(); opt.zero_grad(); loss_fn(model(xb), yb).backward(); opt.step()
        sched.step()

A = build(seed=0); train(*A, 0, 6)                         # uninterrupted
B = build(seed=0); train(*B, 0, 3); save_checkpoint(path, *B, epoch=3)
C = build(seed=123)                                        # "a new process": other weights, other RNG
ep = load_checkpoint(path, *C); train(*C, ep, 6)
# every weight of C must be torch.equal to A's
```

(On CPU with one thread this is exact. If it ever differs by ~1e-7 on another machine, the cause is the CPU's arithmetic, not your code.)
