import re

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"\+\d{1,3}[ -]?(?:\d[ -]?){6,12}\d")
CARD = re.compile(r"\b\d(?:[ -]?\d){12,18}\b")


def mask_email(email):
    # TODO: first character + "***" + "@" + domain
    return email


def luhn_ok(number):
    # TODO: the Luhn check on a string of digits (spaces and dashes ignored)
    return True


def redact(text):
    # TODO: emails, then phones, then Luhn-valid card numbers
    return text


def pii_found(text):
    # TODO: kinds present, in the order email, phone, card
    return []
