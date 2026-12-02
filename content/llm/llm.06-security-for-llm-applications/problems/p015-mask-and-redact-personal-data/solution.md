## Approach

Redaction is a **two-stage** decision: a cheap pattern proposes candidates, and a stricter test confirms them. The pattern for cards deliberately over-matches (any 13 to 19 digits); the Luhn checksum then throws away order numbers, dates and typos, so the log stays readable and the precision stays high. The order of the kinds (email, phone, card) and the "remove before the next kind" rule keep one number from being reported as two kinds.

## Code

```python
def luhn_ok(number):
    digits = number.replace(" ", "").replace("-", "")
    if not digits or not digits.isdigit() or not digits.isascii():
        return False
    total = 0
    for position, char in enumerate(reversed(digits)):
        value = int(char)
        if position % 2 == 1:
            value *= 2
            if value > 9:
                value -= 9
        total += value
    return total % 10 == 0

def redact(text):
    text = EMAIL.sub("[email]", text)
    text = PHONE.sub("[phone]", text)
    return CARD.sub(lambda m: "[card]" if luhn_ok(m.group()) else m.group(), text)

def pii_found(text):
    found = []
    if EMAIL.search(text):
        found.append("email"); text = EMAIL.sub(" ", text)
    if PHONE.search(text):
        found.append("phone"); text = PHONE.sub(" ", text)
    if any(luhn_ok(m.group()) for m in CARD.finditer(text)):
        found.append("card")
    return found
```

## Cost

One pass per pattern, linear in the text. The Luhn check is linear in the length of a candidate (at most 19 digits plus separators).

## Another way

Log **less**: with data minimisation (problem p010) the text that reaches the log has little personal data to redact. For free-text fields use a named-entity step or do not log them; regular expressions find only what has a pattern. Measure any redactor on a labelled set (precision **and** recall, with an interval), as the chapter does with eight examples and warns that eight is too few to claim an accuracy.
