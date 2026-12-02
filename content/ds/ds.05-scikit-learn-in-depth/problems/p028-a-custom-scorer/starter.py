from sklearn.metrics import make_scorer


def within_10pct(y_true, y_pred):
    return 0.0


def within_10pct_scorer():
    return make_scorer(within_10pct)
