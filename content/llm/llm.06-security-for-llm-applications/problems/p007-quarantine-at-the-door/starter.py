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


def quarantine_reasons(text, allowed_domains=ALLOWED_DOMAINS):
    # TODO: return the reasons, in the order of the table in the statement
    return []


def ingest(docs, allowed_domains=ALLOWED_DOMAINS):
    # TODO: return (kept, rejected); rejected holds (doc_id, reasons)
    return list(docs), []
