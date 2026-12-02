import pandas as pd


def named_coefficients(pipe):
    s = pd.Series(pipe[-1].coef_, index=list(pipe[:-1].get_feature_names_out()))
    return s.reindex(s.abs().sort_values(ascending=False).index)
