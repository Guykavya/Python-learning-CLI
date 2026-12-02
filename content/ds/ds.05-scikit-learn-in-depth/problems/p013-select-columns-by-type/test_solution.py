import numpy as np

from solution import make_preprocessor_auto


def dense(out):
    return out.toarray() if hasattr(out, "toarray") else np.asarray(out, dtype=float)


def widths(df):
    n_num = df.select_dtypes(include="number").shape[1]
    levels = sum(df[c].nunique() for c in df.columns if c not in df.select_dtypes(include="number").columns)
    return n_num, levels


def test_picks_columns_by_dtype(cars):
    X = cars[["year", "mileage_km", "owners", "brand", "fuel", "transmission"]]
    out = dense(make_preprocessor_auto().fit_transform(X))
    n_num, levels = widths(X)
    assert out.shape == (len(X), n_num + levels), f"expected {n_num} numeric + {levels} one-hot columns = {n_num + levels}; got {out.shape[1]}."
    assert not np.isnan(out).any(), "missing values must be imputed in both branches."


def test_new_columns_are_picked_up_without_code_changes(cars):
    X = cars[["year", "mileage_km", "brand", "fuel"]].copy()
    X["age"] = 2024 - X["year"]
    X["colour"] = np.where(np.arange(len(X)) % 3 == 0, "white", np.where(np.arange(len(X)) % 3 == 1, "black", "grey"))
    out = dense(make_preprocessor_auto().fit_transform(X))
    n_num, levels = widths(X)
    assert out.shape[1] == n_num + levels, f"the new columns age (number) and colour (text, 3 levels) must be used automatically: expected {n_num + levels} columns, got {out.shape[1]}."


def test_unfitted_and_names(cars):
    ct = make_preprocessor_auto()
    assert not hasattr(ct, "transformers_"), "return it unfitted: the selector looks at the data inside fit."
    ct.fit(cars[["year", "brand"]])
    assert {t[0] for t in ct.transformers_ if t[0] != "remainder"} == {"num", "cat"}, "name the branches 'num' and 'cat'."
    assert list(ct.get_feature_names_out())[0].startswith("num__"), "the numeric branch comes first."
