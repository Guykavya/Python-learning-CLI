import hashlib
import hmac
import re

REDACTIONS = [("email", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")), ("api_key", re.compile(r"\bsk-[A-Za-z0-9-]{6,}\b")),
              ("card", re.compile(r"\b(?:\d[ -]?){13,19}\b")), ("phone", re.compile(r"\+\d{1,3}[ -]?(?:\d[ -]?){6,12}\d"))]      # the chapter's patterns


def redact(text):
    for label, pattern in REDACTIONS:
        text = pattern.sub(f"[{label}]", text)
    return text


def log_record(request, reply, key):
    user = hmac.new(key, request["user_id"].encode("utf-8"), hashlib.sha256).hexdigest()[:16]
    return {
        "request_id": request["id"],
        "user": user,
        "request_chars": len(redact(request["text"])),
        "reply_chars": len(redact(reply["text"])),
        "tools": [call["name"] for call in reply.get("tool_calls") or []],
        "decision": reply["decision"],
    }
