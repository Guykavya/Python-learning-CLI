import pandas as pd


def by_horizon(results, names):
    missing = [n for n in names if n not in results]
    if missing:
        raise ValueError(f"unknown model names: {missing}")
    cols = {n: (results[n]["actual"] - results[n]["forecast"]).abs().groupby(results[n]["horizon"]).mean() for n in names}
    return pd.DataFrame(cols)
