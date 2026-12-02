# Stage planning

Chapter section 3.3. Write `stages_to_run(stages, current_hashes, lock)`, the planning step of `dvc repro`.

**Inputs**
- `stages`: a dict `name -> {"deps": [paths], "outs": [paths]}` (insertion order = the order the stages are written in `dvc.yaml`);
- `current_hashes`: a dict `path -> hash` of the files as they are on disk **now** (a missing file is simply absent);
- `lock`: a dict `path -> hash` of the same files as they were at the **last successful run** (the content of `dvc.lock`).

**Rules**
1. A stage **depends on another stage** if one of its `deps` is one of that stage's `outs`.
2. A stage is **stale** if any path in its `deps` **or** its `outs` has `current_hashes.get(path) != lock.get(path)` (so a file that is
   missing now, or missing in the lock, counts as changed), **or** if any stage it depends on is stale (that stage will rerun and
   rewrite the files).
3. Return the names of the stale stages in a **valid run order**: every stage after the stages it depends on. Among the stages that
   are ready at the same time, the one written **first** in `stages` goes first. (Compute the order for all stages with this rule,
   then keep the stale ones.)
4. If the stages contain a **cycle** (a stage that depends, directly or through others, on itself), raise `ValueError` whose message
   contains the name of at least one stage on the cycle. This is checked even when nothing is stale.

## Example

```python
stages = {"train": {"deps": ["feats", "train.py"], "outs": ["model"]},
          "prep":  {"deps": ["raw"], "outs": ["feats"]}}
lock = {"raw": "1", "feats": "2", "train.py": "3", "model": "4"}
stages_to_run(stages, dict(lock), lock)                    # []
stages_to_run(stages, {**lock, "raw": "9"}, lock)          # ['prep', 'train']  (written order is train, prep)
stages_to_run(stages, {**lock, "train.py": "9"}, lock)     # ['train']
```
