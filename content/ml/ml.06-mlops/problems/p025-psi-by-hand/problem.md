# PSI by hand

Chapter section 7.2. PSI adds one term per bin: `(cur - ref) * ln(cur / ref)`. Rules of thumb: below 0.1 stable, 0.1 to 0.25
moderate, above 0.25 major shift. In this program the shares of three bins are given directly; an empty bin is raised to `eps = 1e-4`
so that the logarithm exists.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first. You need `ln(0.6) = -0.5108`,
`ln 2 = 0.6931`, `ln(5/3) = 0.5108`, `ln(2.5) = 0.9163` and `ln(5000) = 8.5172`; every number is printed with 4 decimals.

```python
import math


def psi_terms(ref, cur, eps=1e-4):
    ref = [max(p, eps) for p in ref]
    cur = [max(q, eps) for q in cur]
    return [(q - p) * math.log(q / p) for p, q in zip(ref, cur)]


def verdict(x):
    return "stable" if x < 0.1 else "moderate" if x < 0.25 else "major"


ref = [0.5, 0.3, 0.2]
for cur in ([0.3, 0.3, 0.4], [0.0, 0.5, 0.5]):
    terms = psi_terms(ref, cur)
    for i, t in enumerate(terms, 1):
        print(f"bin {i}: ref {ref[i - 1]:.2f} cur {cur[i - 1]:.2f} term {t:.4f}")
    total = sum(terms)
    print(f"PSI {total:.4f} {verdict(total)}")
print(f"swapped {sum(psi_terms([0.3, 0.3, 0.4], ref)):.4f}")
```

## Example

For `ref = [0.5, 0.5]` and `cur = [0.25, 0.75]`: the terms are `(-0.25) * ln(0.5) = 0.1733` and `0.25 * ln(1.5) = 0.1014`, so the PSI
is `0.2747`.

## After you answer

In the second scenario one bin has a current share of 0.00. Which bin makes the PSI "major", and what does that say about how PSI
treats a category or a range of values that **disappears** (or appears)?
