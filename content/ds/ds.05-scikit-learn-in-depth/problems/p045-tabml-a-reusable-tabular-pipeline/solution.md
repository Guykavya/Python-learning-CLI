## Approach

Everything that learns is inside one `Pipeline`, so cross-validation, the baseline and serving all use the same preprocessing. One `Config` names the role of every column and `remainder="drop"` keeps unnamed columns out, so a new column in the data cannot silently reach the model. The test rows are touched once, at the end. The report records what is needed to reproduce and to judge the run: configuration, data fingerprint, library versions, the honest cross-validated score, the test score and the baseline.

## Code

See `reference.py` of this problem (about 120 lines). The key lines of `train`:

```python
dev, test = train_test_split(df, test_size=cfg.test_size, random_state=cfg.seed, stratify=df[cfg.target] if clf else None)
cv_model = cross_val_score(build_pipeline(cfg), Xd, yd, cv=cv, scoring=scoring)
baseline = Pipeline([("prep", build_pipeline(cfg)["prep"]), ("model", base_est)]).fit(Xd, yd)
model = build_pipeline(cfg).fit(Xd, yd)
```

## Cost

Six fits of the pipeline per `train` (five folds and the final one) plus the baseline.

## Another way

Add an `ablation` helper (problem 24), a threshold tuner for classification (problem 35) and a calibration step (problem 36) as options of the config. Keep the rule: every new option needs a test that would fail if the option leaked.
