# Valid JSON is not a correct answer

Chapter sections 4.1 and 4.3. A product manager reads the dashboard: "99.4% of extractions pass validation, so the extraction is 99.4% accurate." Your service parses the reply, validates it with the Pydantic schema (types, ranges, the currency list, total = sum of the lines) and checks that the vendor and invoice number appear in the document.

Here is one reply that passed every layer, for the document *"Invoice INV-001 from Acme Ltd, 2 widgets at 5 USD, total 10 USD, dated 1 March 2025. Previous invoice INV-000 dated 1 March 2024."*:

```json
{"vendor": "Acme Ltd", "invoice_number": "INV-000", "currency": "USD", "date": "2024-03-01",
 "lines": [{"description": "Widget", "quantity": 2, "unit_price": 5.0}], "total": 10.0}
```

Write in `answer.md` (about 200 to 300 words):

1. what each layer actually proves, and what it does not;
2. why this reply passed although it is wrong (which values are wrong, and why no layer caught them);
3. what the team needs in order to measure **accuracy**, and what the 99.4% really measures.
