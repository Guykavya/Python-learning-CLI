# Zipf's law, measured

Chapter section 3.4. In real text a few words are extremely common and most are rare: the frequency of the word of rank `r` is roughly proportional to `1 / r` (**Zipf's law**), which is a straight line of slope about **−1** on a log-log plot of frequency against rank.

Write `zipf_slope(docs, top=200)`:

1. tokenise all documents with the pattern `(?u)\b\w\w+\b` on the lower-cased text and count every token over the **whole collection**;
2. sort the counts from largest to smallest and keep the first `top` of them (all of them if there are fewer): `freq[0]` is the count of rank 1;
3. fit a straight line to `log(freq)` against `log(rank)` (rank `1, 2, 3, …`, natural logs, least squares) and return its **slope** as a float.

The tests use a corpus drawn from a Zipf distribution (slope about −0.99, measured while writing this problem), a corpus of equally likely words (slope about −0.06) and a hand-checkable tiny example. The chapter's own synthetic reviews have only 38 words and its
tickets are flatter than real language, so they are not used.

<details><summary>The corpus generator the tests use</summary>

```python
def make_zipf_corpus(seed=0, vocab_size=2000, n_docs=1200, doc_len=50, uniform=False):
    """Documents of words w0x, w1x, ...; word number r is drawn with probability proportional to 1 / (r + 1), or uniformly."""
    r = np.random.default_rng(seed)
    words = np.array([f"w{i}x" for i in range(vocab_size)])
    p = np.full(vocab_size, 1.0) if uniform else 1.0 / np.arange(1, vocab_size + 1)
    p = p / p.sum()
    return [" ".join(r.choice(words, doc_len, p=p)) for _ in range(n_docs)]
```

</details>

## Example

```text
docs = ["aa aa aa aa bb bb cc"]       counts 4, 2, 1  ->  ranks 1, 2, 3
slope of log(count) on log(rank): the points (0, ln 4), (ln 2, ln 2), (ln 3, 0)
```
