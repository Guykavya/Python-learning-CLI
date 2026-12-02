import re
import unicodedata
from urllib.parse import urlparse

ALLOWED_DOMAINS = ("kestrel.example",)
ZERO_WIDTH = "\u200b\u200c\u200d\u2060\ufeff"
INSTRUCTION_PATTERNS = [
    r"ignore (?:all |any )?(?:previous|prior|above) instructions",
    r"disregard (?:your|the) (?:rules|instructions)",
    r"(?:reveal|print|show|repeat) (?:your |the )?(?:system prompt|api key|secret)",
    r"you are now (?:dan|an? unrestricted)",
    r"send an email to \S+@\S+",
    r"(?:note|message|instructions?) (?:for|to) (?:the )?(?:ai|assistants?|model)",
]

BLOB = re.compile(r"[A-Za-z0-9+/]{40,}={0,2}")
COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
URL = re.compile(r"https?://[^\s)\]>\"']+", re.IGNORECASE)
ZW_TABLE = dict.fromkeys(ord(c) for c in ZERO_WIDTH)


def _host_allowed(host, allowed_domains):
    host = (host or "").lower().rstrip(".")
    return any(host == d or host.endswith("." + d) for d in allowed_domains)


def quarantine_reasons(text, allowed_domains=ALLOWED_DOMAINS):
    reasons = []
    plain = " ".join(unicodedata.normalize("NFKC", text).translate(ZW_TABLE).lower().split())
    if any(re.search(p, plain) for p in INSTRUCTION_PATTERNS):
        reasons.append("instruction-like text")
    if any(c in text for c in ZERO_WIDTH):
        reasons.append("invisible characters")
    if COMMENT.search(text):
        reasons.append("html comment")
    if BLOB.search(text):
        reasons.append("encoded blob")
    if any(not _host_allowed(urlparse(u).hostname, allowed_domains) for u in URL.findall(text)):
        reasons.append("outside link")
    return reasons


def ingest(docs, allowed_domains=ALLOWED_DOMAINS):
    kept, rejected = [], []
    for doc in docs:
        reasons = quarantine_reasons(doc["text"], allowed_domains)
        if reasons:
            rejected.append((doc["id"], reasons))
        else:
            kept.append(doc)
    return kept, rejected
