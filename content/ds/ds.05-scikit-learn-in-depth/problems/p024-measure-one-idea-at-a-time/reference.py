from sklearn.model_selection import cross_val_score


def ablation(make_model, X, y, switches, cv):
    def mae(model):
        return float(-cross_val_score(model, X, y, cv=cv, scoring="neg_mean_absolute_error").mean())

    out = {"base": mae(make_model())}
    for s in switches:
        out[s] = mae(make_model(**{s: True}))
    return out
