import numpy as np

from solution import zipf_slope

def make_zipf_corpus(seed=0, vocab_size=2000, n_docs=1200, doc_len=50, uniform=False):
    """Documents of words w0x, w1x, ...; word number r is drawn with probability proportional to 1 / (r + 1), or uniformly."""
    r = np.random.default_rng(seed)
    words = np.array([f"w{i}x" for i in range(vocab_size)])
    p = np.full(vocab_size, 1.0) if uniform else 1.0 / np.arange(1, vocab_size + 1)
    p = p / p.sum()
    return [" ".join(r.choice(words, doc_len, p=p)) for _ in range(n_docs)]


def test_tiny_example_matches_a_line_fit():
    got = zipf_slope(["aa aa aa aa bb bb cc"])
    expected = np.polyfit(np.log([1, 2, 3]), np.log([4, 2, 1]), 1)[0]
    assert isinstance(got, float) and abs(got - expected) < 1e-12, "least-squares slope of log(count) on log(rank), counts sorted from the largest."


def test_zipf_text_has_slope_about_minus_one():
    s = zipf_slope(make_zipf_corpus(0))
    assert -1.15 < s < -0.85, f"slope {s:.2f}: for a Zipf corpus the top-200 words fall on a line of slope about -1 in log-log."


def test_uniform_text_is_flat():
    s = zipf_slope(make_zipf_corpus(0, uniform=True))
    assert abs(s) < 0.15, f"slope {s:.2f}: equally likely words have almost equal counts, a flat line."


def test_top_limits_the_fit_and_short_vocabularies_work():
    docs = make_zipf_corpus(1, n_docs=400)
    assert zipf_slope(docs, top=20) != zipf_slope(docs, top=200), "`top` must limit how many words are used in the fit."
    assert np.isfinite(zipf_slope(["aa bb cc aa bb aa"], top=200)), "fewer words than `top`: use all of them."
