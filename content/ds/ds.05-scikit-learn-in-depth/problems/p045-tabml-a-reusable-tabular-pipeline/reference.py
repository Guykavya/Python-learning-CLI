import dataclasses
import hashlib
import json
import pathlib
import platform

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn import (compose, dummy, ensemble, feature_extraction, impute, linear_model, metrics,
                     model_selection, pipeline, preprocessing)


@dataclasses.dataclass
class Config:
    target: str
    numeric: list
    low_cat: list = dataclasses.field(default_factory=list)
    high_cat: list = dataclasses.field(default_factory=list)
    text: list = dataclasses.field(default_factory=list)
    task: str = "regression"
    model: str = "hgb"
    log_target: bool = False
    seed: int = 0
    test_size: float = 0.2

    @property
    def features(self):
        return list(self.numeric) + list(self.low_cat) + list(self.high_cat) + list(self.text)


def fingerprint(df):
    h = hashlib.sha256(",".join(map(str, df.columns)).encode())
    h.update(pd.util.hash_pandas_object(df, index=False).to_numpy().tobytes())
    return h.hexdigest()[:16]


def make_estimator(cfg):
    reg = cfg.task == "regression"
    if cfg.model == "linear":
        est = linear_model.Ridge(alpha=1.0) if reg else linear_model.LogisticRegression(max_iter=3000)
    elif cfg.model == "forest":
        kw = dict(n_estimators=150, min_samples_leaf=3, random_state=cfg.seed, n_jobs=1)
        est = ensemble.RandomForestRegressor(**kw) if reg else ensemble.RandomForestClassifier(**kw)
    elif cfg.model == "hgb":
        est = (ensemble.HistGradientBoostingRegressor if reg else ensemble.HistGradientBoostingClassifier)(random_state=cfg.seed)
    else:
        raise ValueError(f"unknown model {cfg.model!r}; choose linear, forest or hgb")
    if reg and cfg.log_target:
        est = compose.TransformedTargetRegressor(regressor=est, func=np.log, inverse_func=np.exp)
    return est


def build_pipeline(cfg):
    parts = []
    if cfg.numeric:
        parts.append(("num", pipeline.make_pipeline(impute.SimpleImputer(strategy="median", add_indicator=True), preprocessing.StandardScaler()), list(cfg.numeric)))
    if cfg.low_cat:
        parts.append(("low", pipeline.make_pipeline(impute.SimpleImputer(strategy="most_frequent"), preprocessing.OneHotEncoder(handle_unknown="ignore")), list(cfg.low_cat)))
    if cfg.high_cat:
        te = preprocessing.TargetEncoder(target_type="continuous" if cfg.task == "regression" else "binary", random_state=cfg.seed)
        parts.append(("high", te, list(cfg.high_cat)))
    for col in cfg.text:
        parts.append((f"text_{col}", feature_extraction.text.TfidfVectorizer(ngram_range=(1, 2), min_df=5), col))
    prep = compose.ColumnTransformer(parts, remainder="drop", sparse_threshold=0)
    return pipeline.Pipeline([("prep", prep), ("model", make_estimator(cfg))])


def _scores(cfg, y_true, pred):
    if cfg.task == "regression":
        return {"mae": float(metrics.mean_absolute_error(y_true, pred)), "r2": float(metrics.r2_score(y_true, pred))}
    return {"auc": float(metrics.roc_auc_score(y_true, pred)), "average_precision": float(metrics.average_precision_score(y_true, pred)),
            "brier": float(metrics.brier_score_loss(y_true, pred))}


def _predict(cfg, model, X):
    return model.predict(X) if cfg.task == "regression" else model.predict_proba(X)[:, 1]


def train(cfg, df):
    missing = [c for c in cfg.features + [cfg.target] if c not in df.columns]
    if missing:
        raise ValueError(f"columns not in the data: {missing}")
    clf = cfg.task == "classification"
    dev, test = model_selection.train_test_split(df, test_size=cfg.test_size, random_state=cfg.seed, stratify=df[cfg.target] if clf else None)
    Xd, yd, Xt, yt = dev[cfg.features], dev[cfg.target], test[cfg.features], test[cfg.target]
    scoring = "roc_auc" if clf else "neg_mean_absolute_error"
    cv = (model_selection.StratifiedKFold if clf else model_selection.KFold)(5, shuffle=True, random_state=cfg.seed)
    cv_model = model_selection.cross_val_score(build_pipeline(cfg), Xd, yd, cv=cv, scoring=scoring)
    base_est = dummy.DummyClassifier(strategy="prior") if clf else dummy.DummyRegressor(strategy="mean")
    baseline = pipeline.Pipeline([("prep", build_pipeline(cfg)["prep"]), ("model", base_est)]).fit(Xd, yd)
    model = build_pipeline(cfg).fit(Xd, yd)
    report = {
        "config": dataclasses.asdict(cfg),
        "data": {"fingerprint": fingerprint(df), "rows": len(df), "train_rows": len(dev), "test_rows": len(test)},
        "environment": {"python": platform.python_version(), "sklearn": sklearn.__version__, "pandas": pd.__version__},
        "cv_dev": {"metric": scoring, "mean": float(cv_model.mean()), "std": float(cv_model.std(ddof=1))},
        "test": _scores(cfg, yt, _predict(cfg, model, Xt)),
        "test_baseline": _scores(cfg, yt, _predict(cfg, baseline, Xt)),
    }
    return model, report


def save(model, report, folder):
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, folder / "model.joblib")
    (folder / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True), encoding="utf-8")


class Predictor:
    def __init__(self, folder):
        folder = pathlib.Path(folder)
        self.model = joblib.load(folder / "model.joblib")
        self.report = json.loads((folder / "report.json").read_text(encoding="utf-8"))
        self.cfg = Config(**self.report["config"])
        if self.report["environment"]["sklearn"] != sklearn.__version__:
            raise RuntimeError(f"model trained with scikit-learn {self.report['environment']['sklearn']}, running {sklearn.__version__}")

    def predict(self, df):
        missing = [c for c in self.cfg.features if c not in df.columns]
        if missing:
            raise ValueError(f"missing input columns: {missing}")
        return _predict(self.cfg, self.model, df[self.cfg.features])

    def predict_one(self, record):
        return float(self.predict(pd.DataFrame([record]))[0])
