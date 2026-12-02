# More operations for `Value`

Chapter section 7.2. `solution.py` holds the `Value` of p023 (`+`, `*`, `backward`, all working). Add the operations a small neural
network needs.

**New operations, each with its own `_backward`** (record the input in `_prev`, accumulate with `+=`):

| operation | value | local derivative |
|---|---|---|
| `v ** k` (`k` a plain number) | `x^k` | `k · x^(k−1)` |
| `v.tanh()` | `t = tanh(x)` | `1 − t²` |
| `v.exp()` | `e = e^x` | `e` |
| `v.log()` | `ln x` | `1 / x` |
| `v.relu()` | `max(0, x)` | `1` if the output is `> 0`, else `0` |

**Built from what exists** (no new `_backward`; the graph of `+`, `*` and `**` does the calculus for you):
`-v`, `v - w`, `v / w` (`v · w⁻¹`), and the **reflected** versions Python calls when the number is on the left:
`2 + v` (`__radd__`), `2 * v` (`__rmul__`), `2 - v` (`__rsub__`), `2 / v` (`__rtruediv__`).

Use `math.tanh`, `math.exp`, `math.log` for the numbers. The test checks the value and both gradients of 12 expressions at 3 points
against central finite differences (`eps = 1e-6`, relative tolerance `1e-6`).

## Example

```text
a = Value(0.7); s = 1 / (1 + (-a).exp())         # a sigmoid built from the parts
s.backward()
s.data   ->  0.668188...        a.grad  ->  0.221713...   (= s · (1 − s))
```
