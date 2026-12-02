import numpy as np
import pandas as pd


def assert_no_lookahead(make_features, series, cuts=(300, 500, 700), tol=1e-9):
    full = make_features(series)
    for t in cuts:
        part = make_features(series.iloc[: t + 1])
        a = full.iloc[t].to_numpy(dtype=float)
        b = part.iloc[t].to_numpy(dtype=float)
        differs = ~np.isclose(a, b, atol=tol, equal_nan=True)
        if differs.any():
            cols = [c for c, bad in zip(part.columns, differs) if bad]
            raise AssertionError(f"look-ahead at cut {t}: {cols}")
    return None
