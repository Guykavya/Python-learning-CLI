## Approach

Grounding turns "the model may have invented this" into a cheap, deterministic test for the values that must be **copied** from the source. Normalising avoids false alarms for case and spacing; comparing numbers as numbers avoids false alarms for formatting.

## Code

```python
import re


def _norm(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def check_grounded(invoice, document):
    text = _norm(document)
    numbers = [float(m.replace(",", "")) for m in re.findall(r"\d[\d,]*(?:\.\d+)?", document)]

    def has_number(x):
        return any(abs(x - n) < 0.005 for n in numbers)

    problems = []
    if _norm(invoice.vendor) not in text:
        problems.append(f"vendor {invoice.vendor!r} does not appear in the document")
    if _norm(invoice.invoice_number) not in text:
        problems.append(f"invoice_number {invoice.invoice_number!r} does not appear in the document")
    for i, line in enumerate(invoice.lines):
        if not has_number(line.unit_price):
            problems.append(f"lines.{i}.unit_price {line.unit_price} does not appear in the document")
    if not has_number(invoice.total):
        problems.append(f"total {invoice.total} does not appear in the document")
    return problems
```

## Cost

`O(len(document) · fields)`.

## Another way

The chapter checks vendor and invoice number only; this version adds the numbers. It still misses things: a value can be **present but wrong** (the model copied the subtotal into `total`, which also appears in the document), and a short invoice number can match inside a longer one. Grounding checks presence, not meaning (problem p023).
