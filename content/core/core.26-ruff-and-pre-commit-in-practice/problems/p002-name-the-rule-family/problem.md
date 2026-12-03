# Name the rule family

A Ruff rule code is **letters followed by digits** (chapter section 3): `E501` is the prefix `E` and the number
`501`. The prefix tells you which family of rules the code belongs to.

Write `rule_family(code)` that returns a tuple `(family_name, prefix, number_str)`:

| Prefix | family_name |
|---|---|
| `E` | `"pycodestyle-error"` |
| `W` | `"pycodestyle-warning"` |
| `F` | `"pyflakes"` |
| `I` | `"isort"` |
| `B` | `"bugbear"` |
| `UP` | `"pyupgrade"` |

- Any other prefix gives the family name `"unknown"` (the prefix and number are still returned).
- `number_str` stays a **string** (`"006"`, not `6`), so the leading zeros are kept.
- A code that is not capital letters followed by digits (no letters, no digits, a lower-case letter, an empty
  string, `E-501`, `E501x`) raises `ValueError`.

**Example**

```python
rule_family("E501")    # ("pycodestyle-error", "E", "501")
rule_family("UP006")   # ("pyupgrade", "UP", "006")
rule_family("ZZ9")     # ("unknown", "ZZ", "9")
rule_family("501")     # raises ValueError
```
