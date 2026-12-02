# Cosine search

Chapter section 4.4. A tiny **search engine** is TF-IDF plus a dot product: turn the documents and the query into TF-IDF vectors, and rank the documents by cosine similarity to the query.

Write `search(query, docs, k)`:

- fit `sklearn.feature_extraction.text.TfidfVectorizer()` on `docs` **only** (the query must not change the vocabulary or the idf weights: it is *transformed*, never fitted);
- the rows are already length 1, so the cosine similarity of the query with every document is a dot product;
- return the indices of the `k` most similar documents, most similar first, as a list of Python ints. Documents with similarity **0** are never returned (so the list can be shorter than `k`); ties are broken in favour of the **smaller index**.

Words of the query that are not in the vocabulary are ignored (that is what `transform` does). A query with no known word returns `[]`.

## Example

```text
docs = ["refund my card payment", "reset my password", "refund for the payment please"]
search("refund payment", docs, 2)   ->  [0, 2]          (document 1 shares no word with the query)
search("zzz qqq", docs, 3)          ->  []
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
