## Hint 1

Which kinds of text look like a card number but are not one? Order ids, dates, phone numbers, typos. What single property do real card numbers have that most random digit strings lack?

## Hint 2

Find **candidates** with a regular expression, then **decide** with a function: `CARD.sub(lambda m: "[card]" if luhn_ok(m.group()) else m.group(), text)`. For `luhn_ok`: strip spaces and dashes, reject anything that is not a digit, then walk the digits from the right and double every second one.

For `pii_found`: remove each kind's matches (replace by a space) before looking for the next kind, so that one number is counted once.

## Hint 3

```text
luhn_ok(s): d = s without " " and "-"; if d is empty or not all digits: False
            total = 0; for i, ch in enumerate(reversed(d)): v = int(ch); if i is odd: v *= 2; if v > 9: v -= 9; total += v
            return total % 10 == 0
redact:     text = EMAIL.sub("[email]"); text = PHONE.sub("[phone]"); text = CARD.sub(keep-if-not-Luhn, text)
```
