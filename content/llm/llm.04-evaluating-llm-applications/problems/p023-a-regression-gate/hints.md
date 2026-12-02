## Hint 1

Three loops over three rule groups, plus one decision per failure: failure or warning? Write a small helper `report(metric, message)` that puts the message in the right list. Where must the dataset check go?

## Hint 2

```text
if base hash != new hash: raise ValueError("... different datasets ...")
max_drop: base - new > allowed + 1e-9;  min_level: new < minimum;  max_value: new > ceiling
report(m, text): warnings (prefixed "accepted trade-off: ") if m in accepted else failures
```
