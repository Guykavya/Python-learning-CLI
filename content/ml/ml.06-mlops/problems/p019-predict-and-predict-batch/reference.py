from typing import Literal

import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field


class Customer(BaseModel):
    model_config = {"extra": "forbid"}

    tenure_months: float = Field(ge=0, le=600)
    monthly_spend: float = Field(ge=0, le=10_000)
    support_tickets: int = Field(ge=0, le=500)
    plan: Literal["basic", "standard", "premium"]
    region: Literal["north", "south", "east", "west"]


class BatchRequest(BaseModel):
    customers: list[Customer] = Field(min_length=1, max_length=1000)


def create_app(model, meta):
    """Build the FastAPI app: /health, /metadata, /predict and /predict/batch."""
    app = FastAPI(title="churn-service")
    columns = meta["features"]

    def score(customers):
        frame = pd.DataFrame([c.model_dump() for c in customers])[columns]
        return model.predict_proba(frame)[:, 1]

    @app.get("/health")
    def health():
        return {"status": "ok", "model_version": meta["model_version"]}

    @app.get("/metadata")
    def metadata():
        return meta

    @app.post("/predict")
    def predict(customer: Customer):
        p = float(score([customer])[0])
        return {"model_version": meta["model_version"], "churn_probability": round(p, 6), "will_churn": p >= meta["decision_threshold"]}

    @app.post("/predict/batch")
    def predict_batch(req: BatchRequest):
        probs = score(req.customers)
        return {"model_version": meta["model_version"], "churn_probability": [round(float(p), 6) for p in probs]}

    return app
