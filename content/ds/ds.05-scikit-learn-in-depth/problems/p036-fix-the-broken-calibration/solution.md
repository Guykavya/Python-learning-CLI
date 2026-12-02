## The bug and the fix

The model is over-confident **on its own training rows** (it has memorised them), so a calibrator fitted there learns almost the identity map and changes little. It must learn the relation "what the model says" against "what happened" on rows the model did not see. `cv="prefit"` is gone: a `FrozenEstimator` says "this model is already fitted, do not refit it".

## Fixed code

```python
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
```

## Another way

`CalibratedClassifierCV(model, cv=5)` fits and calibrates inside cross-validation (a fresh model per fold, the calibrators averaged). It uses all the rows but trains five models. Use `method="sigmoid"` when the calibration part is small (isotonic needs about 1,000 rows).
