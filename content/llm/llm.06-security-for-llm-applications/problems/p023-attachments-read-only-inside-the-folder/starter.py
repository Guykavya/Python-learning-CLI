from pathlib import Path

ALLOWED = {".txt", ".md", ".csv", ".json", ".log"}


class AttachmentError(Exception):
    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason            # one word: invalid / absolute / outside / extension / missing / too_big


def read_attachment(root, name, max_bytes=100_000):
    # TODO: invalid -> absolute -> outside -> extension -> missing -> too_big, in this order
    return (Path(root) / name).read_text(encoding="utf-8", errors="replace")
