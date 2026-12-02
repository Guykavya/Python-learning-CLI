import pytest

from solution import directional_failures, invariance_failures


class Fake:
    """A fake model: counts its calls and insists on lists of strings."""

    def __init__(self, fn):
        self.fn, self.calls = fn, 0

    def __call__(self, texts):
        assert isinstance(texts, list) and all(isinstance(t, str) for t in texts), "call the model with a LIST of strings."
        self.calls += 1
        return [self.fn(t) for t in texts]


def keyword_label(t):
    return 1 if ("superb" in t or "titanic" in t) else 0          # wrongly likes the name "titanic"


def keyword_score(t):
    s = 0.5 + 0.3 * t.count("good") - 0.3 * t.count("terrible")
    return min(1.0, max(0.0, s))


def test_invariance_finds_the_name_bias():
    pairs = [("the acting in titanic was bad", "the acting in casablanca was bad"),
             ("the acting in titanic was superb", "the acting in casablanca was superb"),
             ("a dull film", "a dull movie"),
             ("we saw titanic", "we saw jaws")]
    model = Fake(keyword_label)
    assert invariance_failures(model, pairs) == [0, 3], "pairs 0 and 3 change label when only the name changes."
    assert model.calls <= 2, f"the model was called {model.calls} times: batch the texts (at most two calls)."


def test_invariance_all_pass():
    pairs = [("good", "good!"), ("bad", "bad.")]
    assert invariance_failures(Fake(lambda t: len(t) > 10), pairs) == [], "no label changes, no failures."


def test_directional():
    pairs = [("the film was good", "the film was good but the ending is terrible"),
             ("a fun movie", "a fun movie but the ending is terrible"),
             ("the plot is clever", "the plot is clever and good"),
             ("the plot is clever", "the plot is clever indeed")]
    model = Fake(keyword_score)
    got = directional_failures(model, pairs, ["down", "down", "up", "up"])
    assert got == [3], f"got {got}: only pair 3 fails (its score does not move, and 'up' needs a STRICT increase)."
    assert model.calls <= 2, f"the model was called {model.calls} times: batch the texts."


def test_directional_bad_expected():
    with pytest.raises(ValueError):
        directional_failures(Fake(keyword_score), [("a", "b")], ["sideways"])
    with pytest.raises(ValueError):
        directional_failures(Fake(keyword_score), [("a", "b")], ["up", "down"])
