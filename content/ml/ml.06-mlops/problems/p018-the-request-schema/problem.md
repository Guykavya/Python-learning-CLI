# The request schema

Chapter section 5.2. A served model must refuse a bad request **before** it reaches the model. The contract is a pydantic model.
`solution.py` has a `Customer` and a `BatchRequest` that accept anything of the right Python type. Make them strict:

**`Customer`** (all five fields required):
- `tenure_months`: a number, from 0 to 600 (both inclusive);
- `monthly_spend`: a number, from 0 to 10,000 (both inclusive);
- `support_tickets`: an **integer**, from 0 to 500 (both inclusive);
- `plan`: only `"basic"`, `"standard"` or `"premium"` (`typing.Literal`);
- `region`: only `"north"`, `"south"`, `"east"` or `"west"`;
- **extra fields are forbidden**: `model_config = {"extra": "forbid"}` makes `{"discount": 5}` an error instead of being ignored.

**`BatchRequest`**: one field `customers`, a list of `Customer` with **at least 1 and at most 1000** items
(`Field(min_length=1, max_length=1000)`).

The test mounts your models in a tiny FastAPI app and posts JSON with `TestClient`. A bad request must give HTTP **422**, and the
error's `loc` must end with the **name of the field** at fault, so the caller can see what to fix.

## Example

```python
>>> Customer(tenure_months=8.5, monthly_spend=47.0, support_tickets=4, plan="standard", region="north").plan
'standard'
>>> Customer(tenure_months=-3, monthly_spend=47.0, support_tickets=4, plan="standard", region="north")
ValidationError: 1 validation error for Customer
tenure_months
  Input should be greater than or equal to 0 ...
```
