from typing import Literal

import numpy as np
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

NUM, CAT = ["tenure_months", "monthly_spend", "support_tickets"], ["plan", "region"]
COLUMNS = NUM + CAT


class Customer(BaseModel):
    model_config = {"extra": "forbid"}

    tenure_months: float = Field(ge=0, le=600)
    monthly_spend: float = Field(ge=0, le=10_000)
    support_tickets: int = Field(ge=0, le=500)
    plan: Literal["basic", "standard", "premium"]
    region: Literal["north", "south", "east", "west"]


class BatchRequest(BaseModel):
    customers: list[Customer] = Field(min_length=1, max_length=1000)


def _score(model, customers):
    """The colleague's 'fast' serving preprocessing, written by hand."""
    frame = pd.DataFrame([c.model_dump() for c in customers])
    prep = model.named_steps["prep"]
    scaler, onehot = prep.named_transformers_["num"], prep.named_transformers_["cat"]
    frame["monthly_spend"] = frame["monthly_spend"] * 100                      # the billing system thinks in cents
    x_num = (frame[NUM].to_numpy(float) - scaler.mean_) / scaler.scale_
    plan_order = ["premium", "basic", "standard"]                              # sorted by price
    x_plan = np.stack([(frame["plan"] == p).to_numpy(float) for p in plan_order], 1)
    x_region = np.stack([(frame["region"] == r).to_numpy(float) for r in onehot.categories_[1]], 1)
    return model.named_steps["model"].predict_proba(np.hstack([x_num, x_plan, x_region]))[:, 1]


def create_app(model, meta):
    app = FastAPI(title="churn-service")

    @app.get("/health")
    def health():
        return {"status": "ok", "model_version": meta["model_version"]}

    @app.post("/predict")
    def predict(customer: Customer):
        p = float(_score(model, [customer])[0])
        return {"model_version": meta["model_version"], "churn_probability": round(p, 6), "will_churn": p >= meta["decision_threshold"]}

    @app.post("/predict/batch")
    def predict_batch(req: BatchRequest):
        probs = _score(model, req.customers)
        return {"model_version": meta["model_version"], "churn_probability": [round(float(p), 6) for p in probs]}

    return app
