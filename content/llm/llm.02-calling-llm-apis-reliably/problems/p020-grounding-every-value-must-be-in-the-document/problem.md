# Grounding: every value must be in the document

Chapter section 4.2. A schema checks the **shape**; it cannot tell that a plausible vendor name was invented. A **grounding** check compares values with the source text.

Write `check_grounded(invoice, document)` returning a list of problem strings (empty = grounded). `invoice` has the attributes `vendor`, `invoice_number`, `total` and `lines` (each line with `unit_price`); the tests use simple objects.

- **Normalise** text for comparison: lower case, and every run of whitespace replaced by one space (`re.sub(r"\s+", " ", …)`), for the document and for the value.
- `vendor` and `invoice_number`: the normalised value must appear in the normalised document; otherwise add a problem that contains the field name (`"vendor"`, `"invoice_number"`) and the value.
- **Numbers** must appear as numbers: collect every number in the document with `re.findall(r"\d[\d,]*(?:\.\d+)?", document)`, remove thousands separators (commas) and convert with `float`. `total` and each line's `unit_price` must be within `0.005` of one of them (so `1,234.50` in the text matches `1234.5`). Problems name `"total"` or `f"lines.{i}.unit_price"`.

Problems are listed in this order: vendor, invoice_number, the line prices in order, total.

## Example

```text
document: "Invoice  INV-001 from ACME   Ltd: 2 widgets at 1,234.50 USD, total 2,469.00 USD."
vendor "Acme Ltd", invoice_number "INV-001", unit_price 1234.5, total 2469.0   ->  []
vendor "Globex Corporation"                                                      ->  ["vendor 'Globex Corporation' does not appear in the document"]
```
