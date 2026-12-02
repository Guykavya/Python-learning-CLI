# Which stages rerun?

Chapter section 3.3. A `dvc.yaml` pipeline declares, for every stage, the files it **depends on** and the files it **produces**. After
you change one input, DVC reruns the stages that depend on it, and every stage that depends on what those stages produce. This program
models the idea for a four-stage pipeline. The stages are written in a **different order** than the order of the data flow, on purpose.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
stages = {
    "evaluate": {"deps": ["model.pkl", "holdout.csv"], "outs": ["metrics.json"]},
    "train":    {"deps": ["features.csv", "train.py"], "outs": ["model.pkl"]},
    "features": {"deps": ["clean.csv", "features.py"], "outs": ["features.csv"]},
    "prepare":  {"deps": ["raw.csv", "prepare.py"], "outs": ["clean.csv"]},
}


def to_run(changed):
    changed = set(changed)
    ran, passes, progress = [], 0, True
    while progress:
        progress = False
        passes += 1
        for name, st in stages.items():
            if name not in ran and any(d in changed for d in st["deps"]):
                ran.append(name)
                changed |= set(st["outs"])
                progress = True
    return ran, passes


for changed in (["raw.csv"], ["train.py"], ["holdout.csv"], []):
    ran, passes = to_run(changed)
    print(changed, "->", ran, "in", passes, "passes")
```

## Example

For a single stage `{"s": {"deps": ["a"], "outs": ["b"]}}` and `to_run(["a"])`: pass 1 runs `s` (progress), pass 2 finds nothing, so it
returns `(["s"], 2)`.

## After you answer

The real `dvc repro` does not loop like this: it sorts the stages once (a topological order) so that one pass is enough. What does the
loop do instead, and why does the order of the dictionary decide how many passes it needs?
