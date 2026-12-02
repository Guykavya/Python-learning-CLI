from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.frozen import FrozenEstimator
from sklearn.model_selection import train_test_split


def calibrated_model(X_train, y_train, seed=0):
    Xf, Xc, yf, yc = train_test_split(X_train, y_train, test_size=0.3, random_state=seed, stratify=y_train)
    model = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.3, early_stopping=False, random_state=seed)
    model.fit(Xf, yf)
    cal = CalibratedClassifierCV(FrozenEstimator(model), method="isotonic")
    cal.fit(Xc, yc)
    return cal
