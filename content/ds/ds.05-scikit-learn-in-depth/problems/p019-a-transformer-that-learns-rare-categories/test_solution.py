import numpy as np
import pandas as pd
import pytest
from sklearn.base import clone
from sklearn.exceptions import NotFittedError

from solution import RareGrouper


def train():
    return pd.DataFrame({
        "city": ["Delhi"] * 120 + ["Pune"] * 80 + ["Goa"] * 3,
        "fuel": ["petrol"] * 100 + ["diesel"] * 100 + ["gas"] * 3,
    })


def learned_attrs(est):
    return [k for k in vars(est) if k.endswith("_") and not k.startswith("_")]


def test_example():
    g = RareGrouper(min_count=50).fit(train())
    out = g.transform(pd.DataFrame({"city": ["Delhi", "Goa", "Atlantis", np.nan], "fuel": ["gas", "diesel", "petrol", "gas"]}))
    assert out["city"].tolist()[:3] == ["Delhi", "other", "other"], "frequent -> kept; rare (Goa) and never-seen (Atlantis) -> 'other'."
    assert out["city"].isna().sum() == 0 and out["city"].iloc[3] == "other", "a missing value is not frequent: it becomes 'other'."
    assert out["fuel"].tolist() == ["other", "diesel", "petrol", "other"], "every column is handled on its own."


def test_threshold_is_at_least_min_count():
    g = RareGrouper(min_count=80).fit(train())
    assert g.transform(pd.DataFrame({"city": ["Pune"], "fuel": ["petrol"]}))["city"].iloc[0] == "Pune", "a category with exactly min_count rows is frequent (>=)."
    g = RareGrouper(min_count=81).fit(train())
    assert g.transform(pd.DataFrame({"city": ["Pune"], "fuel": ["petrol"]}))["city"].iloc[0] == "other", "81 > 80: Pune is now rare."


def test_the_other_label_and_the_input_are_untouched():
    X = train()
    before = X.copy()
    out = RareGrouper(min_count=50, other="?").fit(X).transform(X)
    assert (out["city"] == "?").sum() == 3, "use the `other` parameter as the label."
    pd.testing.assert_frame_equal(X, before, obj="the input table")


def test_learning_happens_in_fit_only():
    g = RareGrouper(min_count=50)
    assert learned_attrs(g) == [], "__init__ must not learn anything (no attribute ending with _ before fit)."
    with pytest.raises(NotFittedError):
        g.transform(train())
    assert g.fit(train()) is g, "fit returns self."
    assert learned_attrs(g), "store what fit learned in an attribute that ends with an underscore."
    seen_in_test_only = pd.DataFrame({"city": ["Atlantis"] * 500, "fuel": ["gas"] * 500})
    g.transform(seen_in_test_only)
    assert g.transform(pd.DataFrame({"city": ["Atlantis"], "fuel": ["gas"]})).iloc[0, 0] == "other", "transform must not learn: a value that is frequent only in the test rows stays rare."


def test_clone_keeps_settings_and_drops_learning():
    g = RareGrouper(min_count=7, other="x").fit(train())
    c = clone(g)
    assert c.get_params() == {"min_count": 7, "other": "x"}, "get_params must list exactly the constructor arguments."
    assert learned_attrs(c) == [], "a clone is unfitted."


def test_feature_names():
    assert list(RareGrouper().fit(train()).get_feature_names_out()) == ["city", "fuel"], "get_feature_names_out must return the input column names (city, fuel) of the fitted transformer."
