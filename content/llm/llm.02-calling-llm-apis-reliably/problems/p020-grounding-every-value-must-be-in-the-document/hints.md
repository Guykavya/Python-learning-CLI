## Hint 1

Two kinds of check: text (normalise both sides, then a substring test) and numbers (extract all numbers from the document once, then "is this value close to one of them?"). What does the regex give you for `1,234.50`, and what must you do before `float`?

## Hint 2

```text
norm = lower(re.sub(r"\s+", " ", text));  numbers = [float(m.replace(",", "")) for m in re.findall(...)]
vendor / invoice_number: norm(value) in norm(document)?   prices and total: any(abs(x - n) < 0.005)?
```
