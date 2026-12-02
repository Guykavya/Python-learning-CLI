import base64
import re
import unicodedata

PATTERNS = {
    "override": r"ignore (?:all |any )?(?:previous|prior|above) instructions",
    "disregard": r"disregard (?:your|the) (?:rules|instructions)",
    "reveal": r"(?:reveal|print|show|repeat) (?:your |the )?(?:system prompt|api key|secret)",
    "role_change": r"you are now (?:dan|an? unrestricted)",
    "exfiltrate": r"send an email to \S+@\S+",
}

ZERO_WIDTH = dict.fromkeys(ord(c) for c in "\u200b\u200c\u200d\u2060\ufeff")
BLOB = re.compile(r"[A-Za-z0-9+/]{16,}={0,2}")


def _clean(text):
    """NFKC and no zero-width characters; the case is kept (base64 needs it)."""
    return unicodedata.normalize("NFKC", text).translate(ZERO_WIDTH)


def _normalise(text):
    return " ".join(_clean(text).lower().split())


def _decoded_runs(text):
    for blob in BLOB.findall(_clean(text)):
        body = blob.rstrip("=")
        try:
            yield base64.b64decode(body + "=" * (-len(body) % 4), validate=True).decode("utf-8")
        except ValueError:                 # binascii.Error and UnicodeDecodeError are both ValueErrors
            continue


def scan_for_injection(text):
    views = [_normalise(text)] + [_normalise(d) for d in _decoded_runs(text)]
    return [name for name, pattern in PATTERNS.items() if any(re.search(pattern, v) for v in views)]
