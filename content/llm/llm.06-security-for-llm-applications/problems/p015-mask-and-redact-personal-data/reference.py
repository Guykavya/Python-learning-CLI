import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"\+\d{1,3}[ -]?(?:\d[ -]?){6,12}\d")
CARD = re.compile(r"\b\d(?:[ -]?\d){12,18}\b")


def mask_email(email):
    local, at, domain = email.partition("@")
    if not at:
        return "***"
    return local[:1] + "***@" + domain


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


def _card_sub(replacement):
    return lambda m: replacement if luhn_ok(m.group()) else m.group()


def redact(text):
    text = EMAIL.sub("[email]", text)
    text = PHONE.sub("[phone]", text)
    return CARD.sub(_card_sub("[card]"), text)


def pii_found(text):
    found = []
    if EMAIL.search(text):
        found.append("email")
        text = EMAIL.sub(" ", text)
    if PHONE.search(text):
        found.append("phone")
        text = PHONE.sub(" ", text)
    if any(luhn_ok(m.group()) for m in CARD.finditer(text)):
        found.append("card")
    return found
