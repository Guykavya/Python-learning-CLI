from sklearn.model_selection import TunedThresholdClassifierCV


def tuned_threshold(model, X, y, scoring="f1", random_state=0):
    return model.fit(X, y)
