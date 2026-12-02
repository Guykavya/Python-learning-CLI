## Hint 1

List everything that influences epochs 4 to 6. Which of these live in the model, which in the optimiser and scheduler, and which in a
random number generator? Two different generators are used here: which one shuffles, and which one draws dropout masks?

## Hint 2

Every object has a getter and a setter: `state_dict()` / `load_state_dict()` for model, optimiser and scheduler; `gen.get_state()` /
`gen.set_state()` for the data generator; `torch.get_rng_state()` / `torch.set_rng_state()` for the global RNG. All of them return
tensors or plain containers, so `weights_only=True` accepts the file.

## Hint 3

```text
save: torch.save({"model": model.state_dict(), "optimizer": opt.state_dict(), "scheduler": sched.state_dict(),
                  "generator": gen.get_state(), "torch_rng": torch.get_rng_state(), "epoch": epoch}, path)
load: c = torch.load(path, weights_only=True)
      model / opt / sched .load_state_dict(...); gen.set_state(...); torch.set_rng_state(...)
      return int(c["epoch"])
```
