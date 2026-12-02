import pytest

from solution import luhn_ok, mask_email, pii_found, redact

CASES = [
    ("Write to asha@example.com please", ["email"], "Write to [email] please"),
    ("Call +91 98765 00000 tomorrow", ["phone"], "Call [phone] tomorrow"),
    ("Card 4111 1111 1111 1111 expires soon", ["card"], "Card [card] expires soon"),
    ("Card 4111-1111-1111-1111.", ["card"], "Card [card]."),
    ("Card 4111111111111111", ["card"], "Card [card]"),
    ("Card 4111 1111 1111 1112 (typo)", [], "Card 4111 1111 1111 1112 (typo)"),
    ("Order O-1001 shipped on 2026-11-29 at 10:30", [], "Order O-1001 shipped on 2026-11-29 at 10:30"),
    ("Ref 4111-2222 and order 12345678", [], "Ref 4111-2222 and order 12345678"),
    ("asha@example.com paid with 4111 1111 1111 1111, call +91 98765 00000", ["email", "phone", "card"], "[email] paid with [card], call [phone]"),
    ("Old card 4222222222222, a 19-digit 4000000000000000006 and a 20-digit 40000000000000000069", ["card"],
     "Old card [card], a 19-digit [card] and a 20-digit 40000000000000000069"),
]


@pytest.mark.parametrize("text,kinds,redacted", CASES)
def test_the_ten_case_table(text, kinds, redacted):
    assert redact(text) == redacted, f"redact({text!r}): emails, then phones, then cards that pass the Luhn check; everything else stays exactly as it was."
    assert pii_found(text) == kinds, f"pii_found({text!r}) should list {kinds} (in the order email, phone, card)."


@pytest.mark.parametrize("email,masked", [
    ("asha@example.com", "a***@example.com"), ("a@x.io", "a***@x.io"), ("UPPER@Example.COM", "U***@Example.COM"),
    ("first.last+tag@mail.example.org", "f***@mail.example.org"), ("@x.io", "***@x.io"), ("no-at-sign", "***"), ("", "***"),
])
def test_mask_email(email, masked):
    assert mask_email(email) == masked, f"mask_email({email!r}): keep the first character and the domain, hide the rest of the name."


@pytest.mark.parametrize("number,ok", [
    ("4111111111111111", True), ("4111 1111 1111 1111", True), ("4111-1111-1111-1111", True), ("4222222222222", True),
    ("4000000000000000006", True), ("4111111111111112", False), ("1234567890123456", False), ("", False),
    ("4111 1111 1111 111x", False), ("abcdefghijklmnop", False), ("   ", False),
])
def test_luhn(number, ok):
    assert luhn_ok(number) is ok, f"luhn_ok({number!r}) should be {ok}: double every second digit from the right, subtract 9 above 9, sum % 10 == 0; spaces and dashes are ignored; anything else is False."


def test_a_card_number_is_not_also_a_phone_number():
    assert pii_found("card 4111 1111 1111 1111") == ["card"], "a card number must be counted once, as a card."
    assert redact("call +91 98765 00000") == "call [phone]", "a phone number with a country code (+91 ...) must be replaced by [phone]."
    assert pii_found("call 98765 00000") == [], "a national number without a country code (+) is not matched: a documented gap."


def test_every_match_is_replaced_not_only_the_first():
    assert redact("a@x.io and b@y.io; 4111 1111 1111 1111 or 4222222222222") == "[email] and [email]; [card] or [card]", "every match must be replaced, not only the first, and card numbers with or without spaces both become [card]."


def test_redaction_does_not_eat_the_text_around_a_card_number():
    assert redact("card 4111 1111 1111 1111 expires") == "card [card] expires", "the space after the number belongs to the sentence: do not let the pattern swallow a trailing space."


def test_names_and_street_addresses_are_invisible_to_patterns():
    text = "my name is Asha Rao and I live at 4 Hill Rd"
    assert redact(text) == text and pii_found(text) == [], "regular expressions cannot see names or addresses: a documented limit, not a bug."


def test_empty_text():
    assert redact("") == "" and pii_found("") == [], "empty text must redact to empty text and contain no personal data."
