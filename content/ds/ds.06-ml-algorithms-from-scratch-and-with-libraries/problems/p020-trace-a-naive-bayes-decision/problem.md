# Trace a Naive Bayes decision

Chapter section 5.4. A tiny spam filter with three words. Hand-trace the program and write **every line it prints**, in order, in
`answer.txt`. You may use a calculator for the logarithms (natural log), but do not run the code.

```python
import math

counts = {"spam": {"free": 3, "money": 2, "now": 1},
          "ham":  {"free": 1, "money": 0, "now": 3}}
docs = {"spam": 2, "ham": 3}
vocab = ["free", "money", "now"]
alpha = 1
message = "free money now".split()

scores = {}
for c in ["spam", "ham"]:
    total = sum(counts[c].values())
    score = math.log(docs[c] / sum(docs.values()))
    for w in message:
        score += math.log((counts[c][w] + alpha) / (total + alpha * len(vocab)))
    scores[c] = score
    print(f"{c}: {score:.3f}")
print("predicted:", max(scores, key=scores.get))
p_spam = 1 / (1 + math.exp(scores["ham"] - scores["spam"]))
print(f"P(spam) = {p_spam:.3f}")
```

Some logarithms you will need: `ln 0.4 = −0.9163`, `ln 0.6 = −0.5108`, `ln(4/9) = −0.8109`, `ln(1/3) = −1.0986`, `ln(2/9) = −1.5041`,
`ln(2/7) = −1.2528`, `ln(1/7) = −1.9459`, `ln(4/7) = −0.5596`.

## Example

A class with prior 0.5 and one word of probability 0.5 would print a score of `ln 0.5 + ln 0.5 = −1.386`.

## After you answer

"money" never appeared in a ham message. Without smoothing (`alpha = 0`), what would the ham score be, and what would that mean?
