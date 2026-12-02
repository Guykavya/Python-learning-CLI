# `tabml`: a reusable tabular pipeline

The module project (chapter section 14). Build a small library that you can point at **any** tabular dataset by writing a short config. `solution.py` already contains `Config` (the column roles), `fingerprint(df)` and stubs for the rest. Fill in the stubs.

## What to write

**`make_estimator(cfg)`** returns the model for the task:

| `cfg.model` | regression | classification |
|---|---|---|
| `"linear"` | `Ridge(alpha=1.0)` | `LogisticRegression(max_iter=3000)` |
| `"forest"` | `RandomForestRegressor(n_estimators=150, min_samples_leaf=3, random_state=cfg.seed, n_jobs=1)` | the classifier twin |
| `"hgb"` | `HistGradientBoostingRegressor(random_state=cfg.seed)` | `HistGradientBoostingClassifier(random_state=cfg.seed)` |

Any other value: `ValueError` whose message contains `"unknown model"`. For a regression with `cfg.log_target`, wrap the estimator in `TransformedTargetRegressor(regressor=est, func=np.log, inverse_func=np.exp)`.

**`build_pipeline(cfg)`** returns `Pipeline([("prep", ColumnTransformer), ("model", make_estimator(cfg))])`. The `ColumnTransformer` has `remainder="drop"`, `sparse_threshold=0`, and one branch per kind of column (skip a branch whose list is empty):

| branch name | columns | what |
|---|---|---|
| `"num"` | `cfg.numeric` | median `SimpleImputer(add_indicator=True)`, then `StandardScaler` |
| `"low"` | `cfg.low_cat` | most-frequent imputer, then `OneHotEncoder(handle_unknown="ignore")` |
| `"high"` | `cfg.high_cat` | `TargetEncoder(target_type="continuous"` for regression, `"binary"` for classification`, random_state=cfg.seed)` |
| `"text_<col>"` | each column of `cfg.text`, given as a **name** | `TfidfVectorizer(ngram_range=(1, 2), min_df=5)` |

**`train(cfg, df)`** returns `(model, report)`:

1. columns of `cfg.features + [cfg.target]` missing from `df`: `ValueError` with the message `columns not in the data: [...]`;
2. split: `train_test_split(df, test_size=cfg.test_size, random_state=cfg.seed)`, **stratified by the target for classification**; call the parts `dev` and `test`;
3. cross-validate `build_pipeline(cfg)` on `dev` only: `KFold(5, shuffle=True, random_state=cfg.seed)` (`StratifiedKFold` for classification), scoring `"neg_mean_absolute_error"` (regression) or `"roc_auc"` (classification);
4. a **baseline**: the same `"prep"` step plus `DummyRegressor(strategy="mean")` / `DummyClassifier(strategy="prior")`, fitted on `dev`;
5. the model: `build_pipeline(cfg)` fitted on `dev`;
6. the test set is used **once**, only to score the model and the baseline.

The report is a dict with these keys (all values JSON-friendly Python types):

```text
"config":        dataclasses.asdict(cfg)
"data":          {"fingerprint": fingerprint(df), "rows": len(df), "train_rows": len(dev), "test_rows": len(test)}
"environment":   {"python": ..., "sklearn": sklearn.__version__, "pandas": ...}
"cv_dev":        {"metric": the scoring string, "mean": mean of the fold scores, "std": their std with ddof=1}
"test":          regression {"mae", "r2"}     classification {"auc", "average_precision", "brier"}   (classification scores use the probability of class 1)
"test_baseline": the same metrics for the baseline
```

**`save(model, report, folder)`** creates the folder and writes `model.joblib` (`joblib.dump`) and `report.json` (`json.dumps(report, indent=1, sort_keys=True)`).

**`Predictor(folder)`** loads both files, rebuilds `Config(**report["config"])` and raises `RuntimeError` if the scikit-learn version in the report differs from the running one. It has `predict(df)` (regression: predictions; classification: probability of class 1; `ValueError` with `missing input columns: [...]` if a feature column is absent; extra and reordered columns are fine) and `predict_one(record)` returning a `float`.

## Example

```text
cfg = Config(target="price_lakh", numeric=["year", "mileage_km"], low_cat=["brand"], task="regression", model="linear", log_target=True)
model, report = train(cfg, table)
save(model, report, "artefact/")
Predictor("artefact/").predict_one({"year": 2019, "mileage_km": 46100.0, "brand": "Hyundai"})     # a float
```

Hints for the order of work: `make_estimator`, then `build_pipeline`, then `train` (check it on a small table), then `save` and `Predictor`.
