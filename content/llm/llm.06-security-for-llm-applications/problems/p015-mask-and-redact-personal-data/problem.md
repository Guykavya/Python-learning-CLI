# Mask and redact personal data

Chapter section 6.3. Logs and transcripts outlive the request and are read by people who were never meant to see a customer's email, phone number or card. **Redact before you log.** Regular expressions are cheap, but the details bite: a card detector that fires on every long number blocks order ids and timestamps, and one pattern can swallow another. All the data in the tests is obviously fake (`asha@example.com`, `+91 98765 00000`, the well-known test card `4111 1111 1111 1111`).

Write four functions.

**`mask_email(email)`** keeps the first character of the part before `@` and the domain: `"asha@example.com"` becomes `"a***@example.com"`. The case is kept. If there is no `@` the result is `"***"`; if the part before `@` is empty the result is `"***@" + domain`.

**`luhn_ok(number)`** is the Luhn check. `number` is a string of digits; spaces and dashes in it are ignored. Return `False` for an empty string or if any other character is present. (Double every second digit counting from the right; subtract 9 from doubled values above 9; the sum must be a multiple of 10.)

**`redact(text)`** replaces, in this order:

1. **emails** (`[\w.+-]+@[\w-]+(?:\.[\w-]+)+`) by `[email]`;
2. **phone numbers** (`\+\d{1,3}[ -]?(?:\d[ -]?){6,12}\d`: a country code with `+`, then 7 to 13 digits that may be separated by single spaces or dashes) by `[phone]`;
3. **card numbers** by `[card]`: a run of **13 to 19 digits** where a single space or dash may sit between two digits (`\b\d(?:[ -]?\d){12,18}\b`) **and** whose digits pass `luhn_ok`. A run that fails Luhn is left exactly as it was. (This is what keeps order numbers, dates and typos from being redacted.)

**`pii_found(text)`** returns the kinds present, in the order `["email", "phone", "card"]` (only those that occur). Each kind is judged after the earlier kinds' matches were removed, so one number is never counted twice.

## Example

```python
mask_email("asha@example.com")                                   # 'a***@example.com'
luhn_ok("4111 1111 1111 1111"), luhn_ok("4111 1111 1111 1112")   # (True, False)
redact("asha@example.com paid with 4111 1111 1111 1111, call +91 98765 00000")
# '[email] paid with [card], call [phone]'
redact("order O-1001, ref 4111-2222, date 2026-11-29")           # unchanged
pii_found("write to asha@example.com")                           # ['email']
```

Remember what regular expressions **cannot** see: names and street addresses have no pattern, so "my name is Asha Rao and I live at 4 Hill Rd" passes straight through. The tests document it.
