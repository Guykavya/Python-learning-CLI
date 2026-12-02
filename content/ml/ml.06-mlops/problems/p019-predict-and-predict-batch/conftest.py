import os

# Set before NumPy is imported (track notes M2). No network, one BLAS thread, no MLflow hints.
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
os.environ.setdefault("MLFLOW_ENABLE_ARTIFACTS_PROGRESS_BAR", "false")
os.environ.setdefault("DVC_NO_ANALYTICS", "1")

import numpy as np
import pandas as pd
import pytest
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

import warnings

# pandas 3 keeps text in an Arrow-backed dtype; the first string column maps ~1 GB of address space,
# which does not fit next to MLflow under the runner's 1 GiB cap. Plain object columns are enough here.
warnings.filterwarnings("ignore", message=".*infer_string.*")
pd.set_option("future.infer_string", False)

PLANS, REGIONS = ["basic", "standard", "premium"], ["north", "south", "east", "west"]
NUM, CAT, TARGET = ["tenure_months", "monthly_spend", "support_tickets"], ["plan", "region"], "churned"


def make_customers(n, seed=0, spend_shift=1.0, premium_boost=0.0, concept=0.0):
    """Chapter 1.1 generator. Synthetic customers with a KNOWN churn rule.
    spend_shift multiplies spend (data drift), premium_boost moves the premium share up (data drift),
    concept > 0 changes HOW support tickets relate to churn (concept drift)."""
    rng = np.random.default_rng(seed)
    plan = rng.choice(PLANS, n, p=[0.50 - premium_boost, 0.35, 0.15 + premium_boost])
    base = pd.Series(plan).map({"basic": 25.0, "standard": 45.0, "premium": 80.0}).to_numpy()
    spend = (base * rng.lognormal(0.0, 0.30, n) * spend_shift).round(2)
    tenure = rng.gamma(2.0, 12.0, n).round(1)
    tickets = rng.poisson(1.2, n)
    region = rng.choice(REGIONS, n)
    z = -0.7 - 0.035 * tenure + (0.45 - 0.9 * concept) * tickets + 0.008 * (spend - base * spend_shift) + (plan == "premium") * -0.5
    churned = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    return pd.DataFrame({"customer_id": np.arange(n), "tenure_months": tenure, "monthly_spend": spend, "support_tickets": tickets,
                         "plan": plan, "region": region, TARGET: churned})


@pytest.fixture(scope="module")
def fitted():
    """A real scikit-learn pipeline (preprocessing inside) and its metadata, as the chapter exports them."""
    train = make_customers(1500, seed=0)
    prep = ColumnTransformer([("num", StandardScaler(), NUM), ("cat", OneHotEncoder(handle_unknown="ignore"), CAT)])
    model = Pipeline([("prep", prep), ("model", LogisticRegression(C=0.05, max_iter=1000))]).fit(train[NUM + CAT], train[TARGET])
    meta = {"model_name": "churn-model", "model_version": "v7", "data_sha256": "fdd7ed8b31aec4de", "features": NUM + CAT, "decision_threshold": 0.5}
    return model, meta


@pytest.fixture(scope="module")
def customers():
    return make_customers(40, seed=21)[NUM + CAT]
