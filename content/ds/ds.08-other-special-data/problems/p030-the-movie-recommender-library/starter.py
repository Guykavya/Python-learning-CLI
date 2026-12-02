import math

import numpy as np
import pandas as pd

# One file, four models with the SAME interface, and evaluate(): paste your solutions of p023, p024, p025 and p026 here and adapt them.


class Popularity:
    def fit(self, train, n_users, n_items):
        return self


class BiasModel:
    def fit(self, train, n_users, n_items):
        return self


class ItemKNN:
    def fit(self, train, n_users, n_items):
        return self


class BiasMF:
    def fit(self, train, n_users, n_items):
        return self


def evaluate(models, train, test, n_users, n_items, k=10):
    return pd.DataFrame(columns=["rmse", "precision", "ndcg", "coverage"])
