# Bigram loss by hand

Chapter sections 3.1 and 3.2. A bigram model predicts the next character from the current one with counts, smoothed by `k`. Its loss is
the average of `-ln p` over the predicted positions.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import math
from collections import Counter

train, val = "abab", "baa"
vocab = sorted(set(train))
V = len(vocab)
pairs = Counter(zip(train, train[1:]))          # (current, next) -> count
ctx = Counter(train[:-1])                       # how often each character is followed by something
for a in vocab:
    print(a, "->", [pairs[(a, b)] for b in vocab], "context count", ctx[a])


def loss(text, k):
    total = 0.0
    for a, b in zip(text, text[1:]):
        p = (pairs[(a, b)] + k) / (ctx[a] + k * V)
        if p == 0:
            return math.inf
        total -= math.log(p)
    return total / (len(text) - 1)


for k in (1.0, 0.0):
    print(f"k={k}: train loss {loss(train, k):.4f}, held-out loss {loss(val, k):.4f}")
print(f"uniform guess: {math.log(V):.4f}")
```

Useful values: `ln 2 = 0.693147`, `ln 3 = 1.098612`, `ln 4 = 1.386294`, `ln(3/4) = -0.287682`, `ln(2/3) = -0.405465`.
`f"{x:.4f}"` of infinity prints `inf`. `k` is a float, so `k=1.0` prints with its `.0`.

## Example

For `train = "aa"` the only pair is `(a, a)`, `ctx['a'] = 1`, and with `k = 1` and `V = 1` the train loss is `-ln((1 + 1) / (1 + 1)) = 0`.

## After you answer

Which value of `k` would you choose for a real model, and how would you choose it (the chapter tried 1, 0.1 and 0.01)?
