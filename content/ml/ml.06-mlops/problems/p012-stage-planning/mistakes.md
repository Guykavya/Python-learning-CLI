- **Using the written order as the run order**: the test pipeline is written backwards on purpose; prepare must come first.
- **Looking only at `deps`**: DVC also notices a changed or missing **output**. The hand-edited `features.csv` and the missing
  `model.pkl` tests need `outs` in the comparison.
- **Missing files compare equal**: `current_hashes[p]` raises `KeyError`; and `None == None` hides a path that is missing from both.
  Use `.get` on both sides, as the rule says, and note that "missing now but present in the lock" is a change.
- **Marking downstream stale only one step deep**: a changed `raw.csv` must reach `evaluate`, three stages away. Process in
  topological order so staleness spreads.
- **Detecting the cycle only when something is stale**: the statement says it is always checked.
- **Naming no stage in the error**, or a stage that is only downstream of the cycle: name stages that really lie on it.
