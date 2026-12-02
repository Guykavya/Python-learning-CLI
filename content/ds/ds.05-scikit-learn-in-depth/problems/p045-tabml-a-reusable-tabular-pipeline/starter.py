import dataclasses
import hashlib

import numpy as np
import pandas as pd


@dataclasses.dataclass
class Config:
    target: str
    numeric: list
    low_cat: list = dataclasses.field(default_factory=list)      # few levels: one-hot
    high_cat: list = dataclasses.field(default_factory=list)     # many levels: cross-fitted target encoding
    text: list = dataclasses.field(default_factory=list)         # free text: tf-idf
    task: str = "regression"                                     # "regression" | "classification"
    model: str = "hgb"                                           # "linear" | "forest" | "hgb"
    log_target: bool = False                                     # regression only
    seed: int = 0
    test_size: float = 0.2

    @property
    def features(self):
        return list(self.numeric) + list(self.low_cat) + list(self.high_cat) + list(self.text)


def fingerprint(df):
    """A short hash of the column names and the values (given, use it as it is)."""
    h = hashlib.sha256(",".join(map(str, df.columns)).encode())
    h.update(pd.util.hash_pandas_object(df, index=False).to_numpy().tobytes())
    return h.hexdigest()[:16]


def make_estimator(cfg):
    raise NotImplementedError("write make_estimator(cfg): the model of the pipeline")


def build_pipeline(cfg):
    raise NotImplementedError("write build_pipeline(cfg): Pipeline([('prep', ColumnTransformer), ('model', estimator)])")


def train(cfg, df):
    raise NotImplementedError("write train(cfg, df): returns (model, report)")


def save(model, report, folder):
    raise NotImplementedError("write save(model, report, folder)")


class Predictor:
    def __init__(self, folder):
        raise NotImplementedError("write Predictor(folder)")
