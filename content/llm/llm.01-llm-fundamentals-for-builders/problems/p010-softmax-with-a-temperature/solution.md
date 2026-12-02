## Approach

Subtracting the maximum score changes every `exp` by the same factor, which cancels in the ratio, and keeps the largest exponent at `exp(0) = 1`. The temperature is the "sharpness knob": it rescales the gaps between scores. The limit `T → 0` is the argmax, so we define it explicitly.

## Code

```python
import math


def softmax(scores, temperature=1.0):
    if not scores:
        raise ValueError("scores must not be empty")
    if temperature < 0:
        raise ValueError("temperature must not be negative")
    m = max(scores.values())
    if temperature == 0:
        winners = [t for t, s in scores.items() if s == m]
        return {t: (1 / len(winners) if t in winners else 0.0) for t in scores}
    exps = {t: math.exp((s - m) / temperature) for t, s in scores.items()}
    z = sum(exps.values())
    return {t: e / z for t, e in exps.items()}
```

## Cost

`O(vocabulary)`.

## Another way

The chapter's toy model after the word `the`: temperature 1 gives `cat` 0.267, `dog` 0.233, `mouse` 0.167. Lower temperatures concentrate on `cat`; higher ones approach uniform. Remember that **temperature 0 is still not a guarantee** of identical outputs on a real provider (batching and hardware can change the arithmetic); for unit tests use a fake.
