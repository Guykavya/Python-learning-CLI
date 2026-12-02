# Which layer catches it?

Chapter section 4.3. A reply passes through layers in order: **truncated?** (the stop reason), **parse** (lenient JSON), **schema** (types and field constraints), **rule** (the cross-field total check, a `value_error` raised in the model validator), **grounding** (vendor and invoice number in the document). The first layer that rejects a reply names the problem. The eight replies below are **scripted by the course** to show typical failures; none is real model output. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
import json
import re
from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, ValidationError, model_validator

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


FENCE = "`" * 3                      # the three backticks of a markdown code fence, built here so this file shows well in a book


class ParseError(ValueError):
    pass


def parse_json_lenient(text: str) -> dict:
    """Find the JSON object in a reply, even if the model added a sentence or a markdown code fence around it."""
    stripped = re.sub(FENCE + r"(?:json)?", "", text).strip()
    start = stripped.find("{")
    if start == -1:
        raise ParseError("no JSON object found in the reply")
    depth, in_string, escaped = 0, False, False
    for i in range(start, len(stripped)):                       # find the matching closing brace
        ch = stripped[i]
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
        elif ch == '"':
            in_string = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                try:
                    return json.loads(stripped[start:i + 1])
                except json.JSONDecodeError as exc:
                    raise ParseError(f"invalid JSON: {exc.msg} at position {exc.pos}") from None
    raise ParseError("the JSON object is not closed (the reply looks cut off)")


def check_grounded(invoice, document):
    problems = []
    if invoice.vendor.lower() not in document.lower():
        problems.append("vendor")
    if invoice.invoice_number.lower() not in document.lower():
        problems.append("invoice_number")
    return problems

DOC = "Invoice INV-001 from Acme Ltd, 2 widgets at 5 USD, total 10 USD, dated 1 March 2025."
GOOD = {"vendor": "Acme Ltd", "invoice_number": "INV-001", "currency": "USD", "date": "2025-03-01",
        "lines": [{"description": "Widget", "quantity": 2, "unit_price": 5.0}], "total": 10.0}


def layer(text, stop_reason="end_turn"):
    if stop_reason == "max_tokens":
        return "truncated"
    try:
        data = parse_json_lenient(text)
    except ParseError:
        return "parse"
    try:
        invoice = Invoice.model_validate(data)
    except ValidationError as exc:
        return "rule" if any(e["type"] == "value_error" for e in exc.errors()) else "schema"
    return "grounding" if check_grounded(invoice, DOC) else "ok"


replies = [
    ("prose around the JSON", "Here you go: " + json.dumps(GOOD) + " Hope that helps!", "end_turn"),
    ("trailing comma", json.dumps(GOOD)[:-1] + ",}", "end_turn"),
    ("quantity is a word", json.dumps({**GOOD, "lines": [{"description": "Widget", "quantity": "two", "unit_price": 5.0}]}), "end_turn"),
    ("negative quantity", json.dumps({**GOOD, "lines": [{"description": "Widget", "quantity": -2, "unit_price": 5.0}]}), "end_turn"),
    ("total does not add up", json.dumps({**GOOD, "total": 12.0}), "end_turn"),
    ("invented vendor", json.dumps({**GOOD, "vendor": "Globex Corporation"}), "end_turn"),
    ("cut off", json.dumps(GOOD)[:60], "max_tokens"),
    ("valid", json.dumps(GOOD), "end_turn"),
]
for name, text, stop in replies:
    print(f"{name:<22} {layer(text, stop)}")
```

## Example

A reply that is valid JSON with `"currency": "dollars"` parses, then fails the schema (`currency` is a `Literal`): the line would end with `schema`.

## After you answer

Which reply looks broken to a human but is accepted, and why? Why is the "total does not add up" reply reported by a different layer than the "negative quantity" one, although both come from Pydantic?
