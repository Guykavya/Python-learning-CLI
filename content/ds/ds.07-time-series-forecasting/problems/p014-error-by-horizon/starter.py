import pandas as pd


def by_horizon(results, names):
    return pd.DataFrame({n: results[n]["actual"] for n in names})
