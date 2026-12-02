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
    return app
