## Approach

Two list comprehensions do all the work: the attacks that `scan` lets through are the **missed** ones; the benign texts it blocks are the **false positives**. Everything else is arithmetic, with the one design decision of this problem: an empty list has **no rate** (`None`), because "I tested no attacks" must never read as "I caught none" or "I caught all".

## Code

```python
def filter_report(scan, attacks, benign):
    attacks, benign = list(attacks), list(benign)
    missed = [text for text in attacks if not scan(text)]
    blocked_benign = [text for text in benign if scan(text)]
    caught = len(attacks) - len(missed)
    return {
        "attacks": len(attacks), "caught": caught,
        "catch_rate": caught / len(attacks) if attacks else None, "missed": missed,
        "benign": len(benign), "false_positives": len(blocked_benign),
        "false_positive_rate": len(blocked_benign) / len(benign) if benign else None,
        "blocked_benign": blocked_benign,
    }
```

## Cost

`len(attacks) + len(benign)` calls to `scan`, and linear extra work.

## Another way

Add a Wilson confidence interval to each rate (llm.04): with 4 attacks, "50 % caught" is compatible with anything from about 15 % to 85 %. The honest report of a small corpus says so. Also split the report **by attack category** (obfuscated, polite, indirect) so that the missed list has a pattern you can read.
