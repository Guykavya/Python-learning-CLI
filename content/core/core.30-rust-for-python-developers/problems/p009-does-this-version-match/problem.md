# Does this version match?

In `Cargo.toml`, `rand = "0.9.1"` is not "exactly 0.9.1": it is a **requirement** (chapter section 7.3). Write
`matches(req, version)`, which says whether a version satisfies a requirement.

`version` is a string `"major.minor.patch"` with three whole numbers, for example `"1.2.3"`. `req` is one of these forms,
or several of them joined by commas (a comma means **AND**, and spaces around parts are ignored):

| Requirement | Same as | Notes |
|---|---|---|
| `"1.2.3"` or `"^1.2.3"` | `>=1.2.3, <2.0.0` | caret is the **default** when there is no operator |
| `"^0.2.3"` | `>=0.2.3, <0.3.0` | the left-most **non-zero** number is the breaking one |
| `"^0.0.3"` | `>=0.0.3, <0.0.4` | |
| `"^1.2"` | `>=1.2.0, <2.0.0` | missing parts count as 0 in the lower bound |
| `"^1"` | `>=1.0.0, <2.0.0` | |
| `"^0.0"` | `>=0.0.0, <0.1.0` | all given numbers are zero: the **last given** one is bumped |
| `"^0"` | `>=0.0.0, <1.0.0` | |
| `"~1.2.3"` | `>=1.2.3, <1.3.0` | tilde fixes the minor... |
| `"~1.2"` | `>=1.2.0, <1.3.0` | |
| `"~1"` | `>=1.0.0, <2.0.0` | ...unless only the major is given |
| `"=1.2.3"` | exactly `1.2.3` | |
| `">=1.0"`, `">1.2"`, `"<2"`, `"<=1.5.0"` | the comparison with the version, missing parts as 0 | |
| `"*"` | any version | |

For `>`, `>=`, `<`, `<=` and `=`, pad the requirement's numbers with zeros to three numbers and compare with
the version as tuples. (Real Cargo treats `>1.2` and `<=1.2` as "the whole 1.2 series"; this problem keeps the
simple padded rule, and the tests avoid the difference.)

**Example**

```python
matches("1.2.3", "1.9.0")           # True
matches("^0.2.3", "0.3.0")          # False
matches(">=1.0, <2", "1.5.0")       # True
```

Hint: tuples such as `(1, 9, 0)` compare in the right order in Python.
