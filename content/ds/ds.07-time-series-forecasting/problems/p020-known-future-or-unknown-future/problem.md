# Known-future or unknown-future?

Chapter section 6.4. Not every column that exists in the table may be used at forecast time. A column is usable for a forecast `h` days ahead only if its value for the **target day** is available
at the **origin**, `h` days earlier. The program applies the chapter's rule. Hand-trace it and write **every line it prints**, in order, in `answer.txt`.

```python
columns = [
    ("promo calendar", "known", 30),
    ("public holiday flag", "known", 365),
    ("planned price", "known", 14),
    ("temperature forecast", "forecast", 3),
    ("actual temperature", "outcome", 0),
    ("competitor price today", "outcome", 0),
    ("sales lag 1", "lag", 1),
    ("sales lag 7", "lag", 7),
    ("sales lag 14", "lag", 14),
]

def decide(kind, number, h):
    if kind == "known":
        return "use"
    if kind == "forecast":
        return "use the forecast" if number >= h else "not available that far ahead"
    if kind == "lag":
        return "use" if number >= h else "too new"
    return "never"

for h in (7, 2):
    print(f"horizon {h}:")
    usable = []
    for name, kind, number in columns:
        d = decide(kind, number, h)
        print(f"  {name}: {d}")
        if d.startswith("use"):
            usable.append(name)
    print(f"  usable: {len(usable)} of {len(columns)}")
```

For `"forecast"` columns `number` is how many days ahead a forecast of the value exists; for `"lag"` columns it is the lag in days. Each printed line starts with **two spaces**.

## Example

With `h = 5`, `("sales lag 3", "lag", 3)` would print `  sales lag 3: too new`: a lag shorter than the horizon refers to a day that is still in the future at the origin.

## After you answer

Why is "actual temperature" safe in training rows but unusable in deployment, and what does the chapter recommend instead?
