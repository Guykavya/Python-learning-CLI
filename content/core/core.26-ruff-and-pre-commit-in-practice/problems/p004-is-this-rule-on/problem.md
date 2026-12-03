# Is this rule on?

In `[tool.ruff.lint]`, `select` and `ignore` hold **prefixes** of rule codes (chapter section 4). `"E"` means every
code that starts with `E`; `"E501"` means exactly that rule. When a code matches both a `select` entry and an
`ignore` entry, the **more specific** one wins:

> A code is **on** if the **longest** matching `select` prefix is **strictly longer** than the longest matching
> `ignore` prefix. A list with no matching prefix counts as length `-1`. On a **tie**, `ignore` wins.

Write `is_selected(code, select, ignore)` that returns `True` when the rule `code` is on.

| select | ignore | code | on? | why |
|---|---|---|---|---|
| `["E"]` | `["E501"]` | `E501` | no | ignore prefix is longer (4 > 1) |
| `["E"]` | `["E501"]` | `E711` | yes | nothing in ignore matches (-1), select `E` has length 1 |
| `["E501"]` | `["E"]` | `E501` | yes | select is longer (4 > 1) |
| `["E5"]` | `["E501"]` | `E501` | no | ignore is longer |
| `["E50"]` | `["E5"]` | `E501` | yes | select is longer (3 > 2) |
| `["E"]` | `["E"]` | `E501` | no | tie: ignore wins |
| `[]` | `[]` | `E501` | no | no select matches: -1 is not greater than -1 |

**Example**

```python
is_selected("E501", ["E"], ["E501"])     # False
is_selected("E711", ["E"], ["E501"])     # True
```
