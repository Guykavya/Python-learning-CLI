# An invoice schema in Pydantic

Chapter section 4.2. Parsing tells you the reply is JSON; a **schema** tells you it has the right fields, types and values. Write two Pydantic v2 models:

`InvoiceLine`: `description: str` (at least 1 character), `quantity: int` (at least 1), `unit_price: float` (at least 0).

`Invoice`: `vendor: str` (min length 1), `invoice_number: str` (min length 1), `currency` one of `"USD"`, `"EUR"`, `"GBP"`, `"INR"` (a `Literal`), `date` (a `datetime.date`), `lines: list[InvoiceLine]` (at least one line), `total: float` (at least 0), and a **`model_validator(mode="after")`** that raises `ValueError` when the total differs from `round(sum(quantity × unit_price), 2)` by more than `0.01` (the rule that spans fields).

The tests check **which field** each bad input is reported on (the error's location), not the wording of the message, because Pydantic's messages change between versions.

## Example

```text
{"vendor": "Acme Ltd", "invoice_number": "INV-001", "currency": "USD", "date": "2025-03-01",
 "lines": [{"description": "Widget", "quantity": 2, "unit_price": 5.0}], "total": 10.0}       -> valid
same with "quantity": 0     -> error at ("lines", 0, "quantity")
same with "total": 11.0     -> error from the model validator (location ())
```
