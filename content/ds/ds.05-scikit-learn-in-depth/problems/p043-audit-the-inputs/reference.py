import pandas as pd
from pandas.api.types import is_bool_dtype, is_numeric_dtype


def _kind(series):
    return "number" if is_numeric_dtype(series) and not is_bool_dtype(series) else "text"


def audit_inputs(model, X_new, train_kinds):
    train_cols = list(model.feature_names_in_)
    missing = [c for c in train_cols if c not in X_new.columns]
    unexpected = [c for c in X_new.columns if c not in train_cols]
    wrong = [c for c in train_cols if c in X_new.columns and _kind(X_new[c]) != train_kinds[c]]
    return {"missing": missing, "unexpected": unexpected, "wrong_kind": wrong, "ok": not (missing or unexpected or wrong)}
