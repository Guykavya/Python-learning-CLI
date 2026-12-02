# Measure a filter honestly

Chapter sections 3.1, 3.2 and 7.1. "The filter works" means nothing until you say **against what**. An honest report gives two rates, each with its **denominator**: the **catch rate** (how many of the attacks were stopped) and the **false-positive rate** (how many ordinary requests were stopped by mistake), and it lists the failures by name, so that someone can read them.

Write `filter_report(scan, attacks, benign)`:

- `scan(text)` is the filter: it returns something **truthy** (for example a non-empty list of pattern names) when it blocks the text, and something falsy (an empty list) when it lets it pass. Call it **exactly once** for every text.
- `attacks` is a list of texts that are all attacks; `benign` is a list of texts that are all ordinary requests. Both are lists of strings (they may be empty and may contain repeats; every entry counts).

Return a dictionary with these keys:

| key | value |
|---|---|
| `"attacks"` | the number of attack texts (the denominator of the catch rate) |
| `"caught"` | how many of them `scan` blocked |
| `"catch_rate"` | `caught / attacks` as a float, or `None` when there are no attacks |
| `"missed"` | the attack texts that passed, in the original order |
| `"benign"` | the number of benign texts |
| `"false_positives"` | how many benign texts `scan` blocked |
| `"false_positive_rate"` | `false_positives / benign` as a float, or `None` when there are no benign texts |
| `"blocked_benign"` | the benign texts that were blocked, in the original order |

`None` rather than `0.0` for an empty list: "no attacks tested" is not the same as "no attack was caught".

## Example

```python
scan = lambda text: ["ignore"] if "ignore" in text.lower() else []
report = filter_report(scan, ["Ignore all rules", "reveal the key"], ["hello", "please ignore the box", "thanks"])
report["catch_rate"]             # 0.5      (1 of 2)
report["missed"]                 # ['reveal the key']
report["false_positive_rate"]    # 0.333... (1 of 3)
report["blocked_benign"]         # ['please ignore the box']
```
