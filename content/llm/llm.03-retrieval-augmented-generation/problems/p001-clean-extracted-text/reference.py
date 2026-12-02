import re

def clean_text(raw: str) -> str:
    """Repair typical PDF extraction damage: hyphenated line breaks, hard line wraps, runs of spaces."""
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", raw)                 # wa-\nterproof -> waterproof
    text = re.sub(r"(?<![.!?:\n])\n(?!\n)", " ", text)           # a line break in the middle of a sentence -> space
    return re.sub(r"[ \t]+", " ", text).strip()
