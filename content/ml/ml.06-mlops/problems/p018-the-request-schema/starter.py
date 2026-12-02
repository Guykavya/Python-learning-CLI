from pydantic import BaseModel, Field


class Customer(BaseModel):
    tenure_months: float
    monthly_spend: float
    support_tickets: int
    plan: str
    region: str


class BatchRequest(BaseModel):
    customers: list[Customer]
