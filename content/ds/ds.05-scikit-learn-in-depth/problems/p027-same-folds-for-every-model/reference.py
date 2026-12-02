import pandas as pd
from sklearn.model_selection import cross_val_score


def compare_models(models, X, y, cv):
    cols = {name: -cross_val_score(m, X, y, cv=cv, scoring="neg_mean_absolute_error") for name, m in models.items()}
    return pd.DataFrame(cols)
