import numpy as np
from sklearn.compose import ColumnTransformer

from solution import make_preprocessor

NUM = ["year", "mileage_km", "engine_cc", "owners"]
CAT = ["brand", "fuel", "transmission", "city"]


def test_returns_an_unfitted_column_transformer():
    ct = make_preprocessor(NUM, CAT)
    assert isinstance(ct, ColumnTransformer), "return a ColumnTransformer."
    assert not hasattr(ct, "transformers_"), "return it unfitted."


def test_width_and_no_missing_values(cars):
    out = make_preprocessor(NUM, CAT).fit_transform(cars)
    out = out.toarray() if hasattr(out, "toarray") else np.asarray(out, dtype=float)
    levels = sum(cars[c].nunique() for c in CAT)
    assert out.shape == (len(cars), len(NUM) + levels), f"expected {len(NUM)} numeric + {levels} one-hot columns, got {out.shape[1]}."
    assert not np.isnan(out).any(), "missing values are left: impute inside each branch (median for numbers, most frequent for categories)."


def test_numeric_part_is_scaled_and_other_columns_dropped(cars):
    ct = make_preprocessor(NUM, CAT)
    out = ct.fit_transform(cars)
    out = out.toarray() if hasattr(out, "toarray") else np.asarray(out, dtype=float)
    assert np.allclose(out[:, :4].std(axis=0), 1.0, atol=1e-6), "the first block must be the scaled numeric columns (std 1), branch 'num' listed first."
    names = list(ct.get_feature_names_out())
    assert not any("description" in n or "listed_on" in n or "price" in n for n in names), "columns that are in neither list must be dropped."
    assert {t[0] for t in ct.transformers_ if t[0] != "remainder"} == {"num", "cat"}, "name the two branches 'num' and 'cat'."


def test_unseen_category_and_gaps_at_predict_time(cars):
    ct = make_preprocessor(NUM, CAT).fit(cars.iloc[:900])
    new = cars.iloc[900:910].copy()
    new.loc[new.index[0], "city"] = "Atlantis"
    new.loc[new.index[1], "mileage_km"] = np.nan
    out = ct.transform(new)
    out = out.toarray() if hasattr(out, "toarray") else np.asarray(out, dtype=float)
    assert out.shape[0] == 10 and not np.isnan(out).any(), "an unseen city and a missing number must not break or leave NaN."
