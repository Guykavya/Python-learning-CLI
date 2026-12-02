## Approach

The schema states what "a valid invoice" means in code: shapes and types, ranges, a closed set of currencies, and one **invariant** across fields (the total). Each violation is reported at its location, which is what the repair loop sends back to the model.

## Code

```python
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class InvoiceLine(BaseModel):
    description: str = Field(min_length=1)
    quantity: int = Field(ge=1)
    unit_price: float = Field(ge=0)


class Invoice(BaseModel):
    vendor: str = Field(min_length=1)
    invoice_number: str = Field(min_length=1)
    currency: Literal["USD", "EUR", "GBP", "INR"]
    date: date
    lines: list[InvoiceLine] = Field(min_length=1)
    total: float = Field(ge=0)

    @model_validator(mode="after")
    def total_matches_lines(self):
        expected = round(sum(l.quantity * l.unit_price for l in self.lines), 2)
        if abs(expected - self.total) > 0.01:
            raise ValueError(f"total {self.total} does not match the lines, which add up to {expected}")
        return self
```

## Cost

`O(lines)` per validation.

## Another way

`Invoice.model_json_schema()` generates the JSON Schema that the chapter's system prompt embeds, so the prompt and the validator can never drift apart. Put every invariant your data has (totals add up, an end after a start, a percentage between 0 and 100) into a validator: it is a free, deterministic check of things models get wrong.
