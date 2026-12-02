# Fix the broken calibration

Chapter section 10. A boosting model is usually **over-confident**: it says 0.95 where the truth is 0.80. Calibration repairs the probabilities, but only with rows the model has **not been trained on**. A colleague's function trains the model and calibrates on the same rows (and uses `cv="prefit"`, an option removed from recent scikit-learn). Open `solution.py` (it contains their code) and fix `calibrated_model(X_train, y_train, seed=0)` so that it:

1. splits the training data **once** into a fitting part and a calibration part: `train_test_split(X_train, y_train, test_size=0.3, random_state=seed, stratify=y_train)` (the calibration part is the 30 percent);
2. fits `HistGradientBoostingClassifier(max_iter=200, learning_rate=0.3, early_stopping=False, random_state=seed)` on the **fitting** part;
3. wraps it with `FrozenEstimator` (it must not be refitted) and calibrates it with `CalibratedClassifierCV(FrozenEstimator(model), method="isotonic")` fitted on the **calibration** part;
4. returns the fitted calibrated classifier.

## Example

```text
raw model, expected calibration error on new data:      about 0.23
calibrated on its own training rows (colleague):        about 0.16   (barely helps: the model is over-confident there too)
calibrated on separate rows (your version):             about 0.03
```
