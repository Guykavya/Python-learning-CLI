## Approach

The contract is **declarative**: each field says what it accepts and pydantic does the checking, so FastAPI can reject a bad body with
a 422 and an exact path before your code runs. Ranges are `Field(ge=..., le=...)` (inclusive), the closed sets are `Literal`, the
integer type refuses `2.5`, and `extra="forbid"` turns a misspelled field (`"tenure_month": 3`) into an error instead of a request
that silently scores with a missing value.

## Code

```python
class Customer(BaseModel):
    model_config = {"extra": "forbid"}

    tenure_months: float = Field(ge=0, le=600)
    monthly_spend: float = Field(ge=0, le=10_000)
    support_tickets: int = Field(ge=0, le=500)
    plan: Literal["basic", "standard", "premium"]
    region: Literal["north", "south", "east", "west"]


class BatchRequest(BaseModel):
    customers: list[Customer] = Field(min_length=1, max_length=1000)
```

## Complexity

Validation is linear in the number of fields and items.

## Another way

Use an `Enum` class for `plan` and `region` (shown in the OpenAPI docs as a list of values). A contract cannot catch "plausible but
wrong" values, such as spend in cents (4,500 is a valid number): that is the job of the parity test and of drift monitoring in the
next sections.
