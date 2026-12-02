## Hint 1

Work in the order of the problem: the estimator first (a dictionary lookup with an error for the unknown name), then the pipeline (a list of branches built with `if`), then `train`. Print the report of a first run before you write `save` and `Predictor`.

## Hint 2

```text
train:  check columns -> split (stratify for classification) -> cross_val_score on dev only
        -> baseline = Pipeline([("prep", build_pipeline(cfg)["prep"]), ("model", Dummy...)]).fit(dev)
        -> model = build_pipeline(cfg).fit(dev) -> score model and baseline on test ONCE -> report
Predictor: load joblib + json -> Config(**report["config"]) -> version check -> predict(df[cfg.features])
```
