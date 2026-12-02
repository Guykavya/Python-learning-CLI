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


def scan_for_injection(text):
    # TODO: normalise (NFKC, zero-width characters, case, whitespace), decode base64 runs, then match PATTERNS
    return []
