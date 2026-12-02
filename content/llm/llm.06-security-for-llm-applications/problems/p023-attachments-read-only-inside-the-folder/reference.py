from pathlib import Path

ALLOWED = {".txt", ".md", ".csv", ".json", ".log"}


class AttachmentError(Exception):
    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason            # one word: invalid / absolute / outside / extension / missing / too_big


def read_attachment(root, name, max_bytes=100_000):
    if not isinstance(name, str) or not name or "\x00" in name:
        raise AttachmentError("invalid")
    rel = name.replace("\\", "/")
    if rel.startswith("/") or (len(rel) > 1 and rel[1] == ":"):
        raise AttachmentError("absolute")
    root = Path(root).resolve()
    target = (root / rel).resolve()
    try:
        target.relative_to(root)
    except ValueError:
        raise AttachmentError("outside") from None
    if target.suffix.lower() not in ALLOWED:
        raise AttachmentError("extension")
    if not target.is_file():
        raise AttachmentError("missing")
    if target.stat().st_size > max_bytes:
        raise AttachmentError("too_big")
    return target.read_text(encoding="utf-8", errors="replace")
