## Hint 1

Field constraints come from `Field(...)`: `min_length` for strings and lists, `ge` for numbers. A fixed set of strings is a `Literal[...]`. Which part of Pydantic can see several fields at once?

## Hint 2

```text
quantity: int = Field(ge=1);  currency: Literal["USD", "EUR", "GBP", "INR"];  lines: list[InvoiceLine] = Field(min_length=1)
@model_validator(mode="after")
def total_matches_lines(self): expected = round(sum(q * p), 2); if abs(expected - self.total) > 0.01: raise ValueError(...); return self
```
