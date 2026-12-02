## Hint 1

Which rows must the calibrator see? Can they be the same rows the model memorised?

## Hint 2

```text
fit part, calibration part = train_test_split(..., test_size=0.3, random_state=seed, stratify=y)
model = HistGradientBoostingClassifier(...).fit(fit part)
CalibratedClassifierCV(FrozenEstimator(model), method="isotonic").fit(calibration part)
```
