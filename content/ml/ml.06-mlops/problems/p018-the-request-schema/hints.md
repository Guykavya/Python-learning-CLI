## Hint 1

Which pydantic function puts a lower and an upper bound on a number? Is "greater than or equal" what the statement asks for at the
borders?

## Hint 2

How do you say "only these three strings" in a type annotation? And what does pydantic do with a field that the model does not know,
unless you tell it otherwise? For the batch, which two arguments of `Field` limit the length of a list?

## Hint 3

```text
tenure_months: float = Field(ge=0, le=600)         monthly_spend: Field(ge=0, le=10_000)    support_tickets: int = Field(ge=0, le=500)
plan: Literal["basic", "standard", "premium"]       region: Literal["north", "south", "east", "west"]
model_config = {"extra": "forbid"}
customers: list[Customer] = Field(min_length=1, max_length=1000)
```
