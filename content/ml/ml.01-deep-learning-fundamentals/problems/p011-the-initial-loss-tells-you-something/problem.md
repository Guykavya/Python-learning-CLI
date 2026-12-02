# The initial loss tells you something

Chapter sections 4.2 and 4.4. Before training, a well-initialised classifier outputs logits close to 0, so every class gets
probability about `1/C` and the cross-entropy is about `ln C`. A first loss far from `ln C` is a warning sign. The function below is
the log-sum-exp cross-entropy of **one** example, in plain Python.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import math


def ce(logits, y):
    m = max(logits)
    lse = m + math.log(sum(math.exp(v - m) for v in logits))
    return lse - logits[y]


for C in [2, 10, 100]:
    print(f"C = {C}: loss {ce([0.0] * C, 0):.3f}, ln C = {math.log(C):.3f}")

wrong = [0.0] * 10
wrong[3] = 5.0
print(f"confident and wrong: {ce(wrong, 0):.3f}")

right = [0.0] * 10
right[0] = 5.0
print(f"confident and right: {ce(right, 0):.3f}")
```

Useful values: `ln 2 = 0.693147`, `ln 10 = 2.302585`, `ln 100 = 4.605170`, `e^(−5) = 0.0067379`, and for small `x`,
`ln(1 + x) ≈ x − x²/2`.

## Example

With 4 classes and all-zero logits the first loop would print `C = 4: loss 1.386, ln C = 1.386`.

## After you answer

- A 10-class network prints a first loss of 7.8. What does that say about its initial logits (section 4.4)?
- Why is the confident-and-wrong loss almost exactly the size of the wrong logit?
