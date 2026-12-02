# Negation

Chapter sections 6.5 and 6.6. A bag of words cannot tell "good" from "not good". One cure is **bigrams**; another is to **mark the words that follow a negation**, so that `not good` becomes the features `not` and `not_good`, and `not_good` is a different word from `good`.

Write `negation_features(text, scope=1)` returning a string for the vectoriser (use it as `TfidfVectorizer(preprocessor=negation_features)`):

1. lower-case the text and cut it into pieces with the regular expression `[a-z0-9']+|[.,;:!?]` (words and punctuation marks);
2. keep a counter `left = 0`. For every piece `w`, in order:
   - if `w` is punctuation: set `left = 0` and **drop** the piece;
   - otherwise: if `left > 0` output `"not_" + w` and decrease `left` by 1, else output `w`; **then**, if `w` is `"not"` or `"never"`, set `left = scope`;
3. return the output pieces joined by single spaces.

The tests check the rule on examples and then the **effect**: on 1,500 synthetic reviews (a separate split, same folds as the plain model) the accuracy on the reviews that contain "not" rises from about 0.36 to above 0.90, and the overall accuracy by more than 0.15.

## Example

```text
negation_features("It was not good, but cheap.")            -> "it was not not_good but cheap"
negation_features("never very good", scope=2)                -> "never not_very not_good"
negation_features("not good. Very good")                      -> "not not_good very good"
```

<details><summary>The review generator the tests use (chapter section 1.3)</summary>

```python
POS = "good great excellent love amazing perfect fantastic reliable smooth happy".split()
NEG = "bad terrible awful hate broken useless poor slow disappointing annoying".split()
NEUTRAL = "the a this product item it was is very really quite overall bought delivery price quality battery screen".split()

def make_reviews(n=3000, seed=0):
    r = np.random.default_rng(seed)
    rows = []
    for _ in range(n):
        positive = r.random() < 0.5
        words = list(r.choice(NEUTRAL, r.integers(3, 8)))
        for _ in range(r.integers(1, 4)):
            u = r.random()
            if u < 0.22:                                                       # negation: flips the meaning of the next word
                w = r.choice(NEG if positive else POS)
                words += ["not", w]                                            # "not bad" is positive, "not good" is negative
            elif u < 0.30:                                                     # a misleading word of the other sentiment
                words.append(r.choice(NEG if positive else POS))
            else:
                words.append(r.choice(POS if positive else NEG))
        rows.append((" ".join(words), int(positive)))
    return pd.DataFrame(rows, columns=["text", "positive"])
```

</details>
