from sklearn.model_selection import TunedThresholdClassifierCV


def tuned_threshold(model, X, y, scoring="f1", random_state=0):
    return TunedThresholdClassifierCV(model, scoring=scoring, cv=5, random_state=random_state).fit(X, y)
