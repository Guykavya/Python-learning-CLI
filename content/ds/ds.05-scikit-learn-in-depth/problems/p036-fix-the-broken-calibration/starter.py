from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier


def calibrated_model(X_train, y_train, seed=0):
    model = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.3, early_stopping=False, random_state=seed)
    model.fit(X_train, y_train)
    cal = CalibratedClassifierCV(model, cv="prefit", method="isotonic")
    cal.fit(X_train, y_train)
    return cal
