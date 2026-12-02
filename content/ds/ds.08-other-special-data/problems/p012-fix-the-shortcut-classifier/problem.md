# Fix the shortcut classifier

Chapter section 5.4. A text model can score very well for the wrong reason. In the development data of this support desk, the ticket text ends with `Handled by agent_asha` (or `agent_ben`, `agent_chen`, `agent_dev`), and in **90% of the cases the agent is the category's "usual agent"**. In deployment, tickets are assigned at random. A
classifier trained on the raw text learns the agent names as features: excellent cross-validation, poor deployment (the chapter measured 0.980 in cross-validation and 0.882 on the new period). The `starter.py` is that classifier.

Fix it. Write two functions:

1. `strip_signature(text)`: remove the signature `Handled by agent_<name>` (any capitalisation; `<name>` is word characters) and return the text stripped of leading and trailing whitespace. Text without a signature comes back unchanged (after the strip).
2. `train_classifier(texts, labels)`: return a **fitted** `Pipeline` of a `TfidfVectorizer` whose **preprocessor** removes the signature **and lower-cases**, and a `LogisticRegression(max_iter=2000)`. The cleaning must live **inside the pipeline**, so that raw tickets (with a signature) can be passed to `predict`.

The tests train on 2,400 tickets with the shortcut and check: no `agent` token in the vocabulary; the predictions do not change when the agent name in a ticket is replaced by another one; and an accuracy of at least **0.91 on the new period** (measured: 0.935 for the fixed model, 0.882 for the shortcut model).

Expected output of `strip_signature`:

```text
strip_signature("Card refund please. Handled by agent_asha")  ->  "Card refund please."
strip_signature("login code otp blocked.")                      ->  "login code otp blocked."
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
