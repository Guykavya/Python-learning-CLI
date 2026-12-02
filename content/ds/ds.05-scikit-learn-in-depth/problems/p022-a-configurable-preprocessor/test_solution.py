import numpy as np
import pytest
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import OneHotEncoder

from solution import make_prep

LOW = ["brand", "fuel", "transmission", "city"]
NUM = ["year", "mileage_km", "engine_cc", "owners"]


def widths(X):
    """Expected number of columns of every branch, computed from the data with the library tools directly."""
    n_ind = int(X[NUM].isna().any().sum())
    low = sum(X[c].nunique() for c in LOW)
    model = OneHotEncoder(handle_unknown="ignore", min_frequency=0.01).fit(X[["model"]]).get_feature_names_out().size
    text = len(TfidfVectorizer(ngram_range=(1, 2), min_df=10).fit(X["description"]).vocabulary_)
    return {"num": 4 + n_ind, "low": low, "model_ohe": model, "model_te": 1, "age": 2, "text": text, "poly": 9}


def run(prep, table):
    X, y = table
    out = prep.fit_transform(X, y)
    assert isinstance(out, np.ndarray) and out.ndim == 2, "sparse_threshold=0 makes the output a dense NumPy array."
    assert not np.isnan(out).any(), "no NaN may be left: impute inside each branch."
    return out.shape[1]


def test_base(table):
    w = widths(table[0])
    got = run(make_prep(), table)
    assert got == w["num"] + w["low"] + w["model_ohe"], f"base = num ({w['num']}, with indicators) + low ({w['low']}) + model_ohe ({w['model_ohe']}) = {w['num'] + w['low'] + w['model_ohe']}; got {got}."


@pytest.mark.parametrize("switch,extra", [("age", "age"), ("text", "text"), ("poly", "poly")])
def test_each_switch_adds_its_columns(table, switch, extra):
    w = widths(table[0])
    base = run(make_prep(), table)
    got = run(make_prep(**{switch: True}), table)
    assert got - base == w[extra], f"switch {switch}=True must add {w[extra]} columns; it added {got - base}."


def test_target_encoding_replaces_the_one_hot_model(table):
    w = widths(table[0])
    base = run(make_prep(), table)
    got = run(make_prep(target_encode=True), table)
    assert got == base - w["model_ohe"] + 1, "target_encode=True must REPLACE the model one-hot columns by one target-encoded column."


def test_all_switches_together_and_branch_names(table):
    w = widths(table[0])
    prep = make_prep(age=True, text=True, poly=True, target_encode=True)
    got = run(prep, table)
    assert got == w["num"] + w["low"] + 1 + 2 + w["text"] + 9, "all switches: num + low + 1 (target encoding) + 2 (age) + tf-idf + 9 (poly)."
    assert isinstance(prep, ColumnTransformer) and prep.sparse_threshold == 0 and prep.remainder == "drop", "the preprocessor must be a ColumnTransformer with remainder='drop' and sparse_threshold=0 so the output is a dense array."
    names = [t[0] for t in prep.transformers]
    assert names == ["num", "low", "model_te", "age", "text", "poly"], f"branch names in order: got {names}."


def test_keyword_only():
    with pytest.raises(TypeError):
        make_prep(True)
