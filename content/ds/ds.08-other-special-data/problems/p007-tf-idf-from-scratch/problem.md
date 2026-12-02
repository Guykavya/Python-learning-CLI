# TF-IDF from scratch

Chapter sections 4.1 to 4.5. Write `tfidf_scratch(count_matrix, smooth=True, sublinear=False)` for a sparse count matrix `X` (documents × words, every word occurs in at least one document). Return `(T, idf)`: `T` a `csr_matrix` of the same shape, `idf` a 1-D array with one value per column.

1. `df` = number of documents containing each word; `N` = number of documents.
2. `idf = ln((1 + N) / (1 + df)) + 1` if `smooth`, else `ln(N / df) + 1`.
3. `tf` = the counts; if `sublinear`, replace each **non-zero** count `c` by `1 + ln(c)`.
4. Multiply each column by its `idf`.
5. Scale each row to Euclidean length 1. A row with no words stays all zeros (do not divide by 0).

The tests compare with `sklearn.feature_extraction.text.TfidfTransformer(smooth_idf=smooth, sublinear_tf=sublinear)` for **all four switch combinations**, to 1e-12. Keep the matrix sparse: do not call `.toarray()` on the whole matrix.

## Example

```text
counts = [[2, 0, 1], [0, 3, 1]]        N = 2,  df = [1, 1, 2]
smooth idf = [ln(3/2)+1, ln(3/2)+1, ln(3/3)+1] = [1.405, 1.405, 1.0]
row 0 before normalising: [2.811, 0, 1.0]  ->  [0.942, 0, 0.335]
```

<details><summary>The ticket generator the tests use (chapter section 1.3)</summary>

```python
CLASS_WORDS = {
    "billing":  "invoice charge charged refund payment card billing receipt subscription price overcharged coupon renewal".split(),
    "login":    "password login log signin locked reset username verification email code otp access blocked".split(),
    "shipping": "delivery shipped courier tracking parcel package delayed address arrived warehouse dispatch shipment".split(),
    "bug":      "crash error freezes screen button loads slow bug broken update fails glitch stuck".split(),
}
SHARED = "account order app website customer please help issue problem support team".split()
FILLER = "the my i is a to and it for with on this that have has not can you we please thanks hello hi since today yesterday again".split()

def typo(w, r):
    """About 12% of longer words get a typing slip: swapped neighbours, a dropped letter or a doubled letter."""
    if len(w) > 4 and r.random() < 0.12:
        i = int(r.integers(1, len(w) - 2))
        kind = r.integers(3)
        if kind == 0:
            return w[:i] + w[i + 1] + w[i] + w[i + 2:]
        if kind == 1:
            return w[:i] + w[i + 1:]
        return w[:i] + w[i] + w[i:]
    return w

def make_tickets(n=2400, seed=0, agent_shortcut=None):
    """agent_shortcut: dict class -> probability that the ticket is handled by that class's 'usual' agent (a spurious signal)."""
    r = np.random.default_rng(seed)
    classes = list(CLASS_WORDS)
    agents = {"billing": "agent_asha", "login": "agent_ben", "shipping": "agent_chen", "bug": "agent_dev"}
    rows = []
    for _ in range(n):
        c = classes[r.integers(4)]
        other = classes[r.integers(4)]
        words = []
        for _ in range(r.integers(7, 16)):
            u = r.random()
            if u < 0.40:   words.append(r.choice(CLASS_WORDS[c]))
            elif u < 0.50: words.append(r.choice(CLASS_WORDS[other]))               # a second topic leaks in
            elif u < 0.65: words.append(r.choice(SHARED))
            else:          words.append(r.choice(FILLER))
        words = [typo(w, r) for w in words]
        text = " ".join(words).capitalize() + "."
        if agent_shortcut is not None:
            names = list(agents.values())
            a = agents[c] if r.random() < agent_shortcut else names[r.integers(4)]
            text += f" Handled by {a}"
        rows.append((text, c))
    return pd.DataFrame(rows, columns=["text", "label"])
```

</details>
