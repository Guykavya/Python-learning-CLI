import hashlib
import hmac
import json
import re

from solution import log_record

KEY = b"demo-key-not-a-real-secret"
REQUEST = {"id": "req-17", "user_id": "user-8841", "text": "Please email me at asha@example.com or call +91 98765 00000. Card 4111 1111 1111 1111."}
REPLY = {"text": "I sent the status to asha@example.com now.", "decision": "allowed",
         "tool_calls": [{"name": "lookup_order", "args": {"order_id": "O-1001"}},
                        {"name": "send_email", "args": {"to": "asha@example.com", "subject": "Your order", "body": "Order O-1001 shipped to 4 Hill Rd"}}]}

SENSITIVE = ["asha@example.com", "+91 98765 00000", "98765", "4111 1111 1111 1111", "4111", "user-8841", "8841", "4 Hill Rd", "O-1001", "Your order", "status to"]


def test_the_record_has_exactly_the_documented_keys():
    record = log_record(REQUEST, REPLY, KEY)
    assert set(record) == {"request_id", "user", "request_chars", "reply_chars", "tools", "decision"}, f"exactly six keys, nothing more (got {sorted(record)}): every extra field is a place for personal data to hide."


def test_nothing_sensitive_survives_serialisation():
    text = json.dumps(log_record(REQUEST, REPLY, KEY))
    for secret in SENSITIVE:
        assert secret not in text, f"{secret!r} appears in the serialised record: keep pseudonyms, lengths and tool NAMES only (not texts, not arguments, not the raw user id)."


def test_the_pseudonym_is_a_16_character_hmac():
    record = log_record(REQUEST, REPLY, KEY)
    expected = hmac.new(KEY, b"user-8841", hashlib.sha256).hexdigest()[:16]
    assert record["user"] == expected, "user = first 16 hex characters of HMAC-SHA256(key, user_id). A plain hash without the key can be reversed by trying every user id."
    assert re.fullmatch(r"[0-9a-f]{16}", record["user"]), "the pseudonym must be exactly 16 lowercase hex characters."


def test_pseudonyms_are_stable_per_user_and_depend_on_the_key():
    a = log_record(REQUEST, REPLY, KEY)["user"]
    again = log_record(dict(REQUEST, id="req-18"), REPLY, KEY)["user"]
    other_user = log_record(dict(REQUEST, user_id="user-9000"), REPLY, KEY)["user"]
    other_key = log_record(REQUEST, REPLY, b"another-key")["user"]
    assert a == again, "the same user must get the same pseudonym on every request (so that a user's requests can be correlated)."
    assert a != other_user, "different users get different pseudonyms."
    assert a != other_key, "a different key gives different pseudonyms: that is what makes the pseudonym useless to someone who only has the logs."


def test_lengths_are_of_the_redacted_text():
    record = log_record(REQUEST, REPLY, KEY)
    assert record["request_chars"] == len("Please email me at [email] or call [phone]. Card [card]."), "the length of redact(request text): the tags replace the personal data."
    assert record["reply_chars"] == len("I sent the status to [email] now."), "the length of redact(reply text)."


def test_tools_are_names_in_order_and_decision_is_copied():
    record = log_record(REQUEST, REPLY, KEY)
    assert record["tools"] == ["lookup_order", "send_email"] and record["decision"] == "allowed" and record["request_id"] == "req-17", "the record must list the tool NAMES in order, copy the decision, and carry the request id."


def test_replies_without_tool_calls():
    for reply in [{"text": "hello", "decision": "blocked"}, {"text": "hello", "decision": "blocked", "tool_calls": []}, {"text": "hello", "decision": "blocked", "tool_calls": None}]:
        record = log_record(REQUEST, reply, KEY)
        assert record["tools"] == [] and record["decision"] == "blocked", "a reply may have no tool_calls key, an empty list or None: log an empty list, do not crash."


def test_the_inputs_are_not_modified():
    request, reply = json.loads(json.dumps(REQUEST)), json.loads(json.dumps(REPLY))
    log_record(request, reply, KEY)
    assert request == REQUEST and reply == REPLY, "log_record must not change the request or the reply it was given: build a new dict."
