from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class InvoiceLine(BaseModel):
    description: str
    quantity: int
    unit_price: float


class Invoice(BaseModel):
    vendor: str
    invoice_number: str
    currency: str
    date: date
    lines: list[InvoiceLine]
    total: float
