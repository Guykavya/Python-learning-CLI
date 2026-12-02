# Cyclical month features

Chapter section 7. A month number puts December (12) and January (1) **eleven steps apart**, although they are neighbours. Encoding the month as a point on a circle fixes this. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run the code before you write your answer.

```python
import numpy as np


def cyc(month):
    angle = 2 * np.pi * month / 12
    return round(float(np.sin(angle)), 3) + 0.0, round(float(np.cos(angle)), 3) + 0.0


def dist(m1, m2):
    (s1, c1), (s2, c2) = cyc(m1), cyc(m2)
    return round(float(np.hypot(s1 - s2, c1 - c2)), 3)


for m in (12, 1, 6):
    print(m, cyc(m))
print(dist(12, 1), dist(12, 6), abs(12 - 1), abs(12 - 6))
```

Helpful values: `sin(30 degrees) = 0.5`, `cos(30 degrees) = 0.866`, `sin(360 degrees) = 0`, `sin(180 degrees) = 0`. The `+ 0.0` only removes a tiny negative sign (`-0.0` becomes `0.0`), so you can ignore it. `np.hypot(a, b)` is `sqrt(a*a + b*b)`; use `sqrt(0.268) = 0.5177` where needed, rounded to 3 decimals by the code.

## Example

`cyc(3)` is the angle of 90 degrees, so it prints `(1.0, 0.0)`.

## After you answer

- Why are **two** columns (sin and cos) needed, not just one?
