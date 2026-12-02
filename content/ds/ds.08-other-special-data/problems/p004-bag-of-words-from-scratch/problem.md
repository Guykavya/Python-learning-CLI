# Bag of words from scratch

Chapter sections 3.1 and 3.2. A **bag of words** represents a document by how many times each vocabulary word occurs in it and throws away the order. With `V` words and `N` documents you get an `N × V` matrix of counts, stored **sparse** (almost all entries are 0).

Write `bow_scratch(docs)` returning `(vocab, X)`:

- tokenise every document with the pattern `(?u)\b\w\w+\b` on the lower-cased text (the default rule of `CountVectorizer`, problem p001);
- `vocab` is the **sorted** list of all distinct tokens;
- `X` is a `scipy.sparse.csr_matrix` of shape `(len(docs), len(vocab))` with `X[i, j]` = how many times word `j` occurs in document `i`. A document with no tokens gives a row of zeros.

The tests compare your vocabulary and matrix with `CountVectorizer().fit_transform(docs)` exactly. `docs` may be a list or a `pandas.Series`.

## Example

```text
docs = ["Refund my card payment", "refund refund"]
vocab = ['card', 'my', 'payment', 'refund']
X = [[1, 1, 1, 1],
     [0, 0, 0, 2]]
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
