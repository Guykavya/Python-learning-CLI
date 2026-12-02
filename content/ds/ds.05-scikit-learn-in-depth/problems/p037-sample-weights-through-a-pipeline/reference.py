def fit_weighted(pipe, X, y, w):
    return pipe.fit(X, y, ridge__sample_weight=w)
