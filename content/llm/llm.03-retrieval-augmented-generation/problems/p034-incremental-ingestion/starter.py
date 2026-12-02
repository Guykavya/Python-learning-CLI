"""Given helpers (chapter sections 2 and 8). Write LibraryStore below them."""
import hashlib
import re
import sqlite3
from pathlib import Path


def clean_text(raw: str) -> str:
    """Repair typical PDF extraction damage: hyphenated line breaks, hard line wraps, runs of spaces."""
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", raw)                 # wa-\nterproof -> waterproof
    text = re.sub(r"(?<![.!?:\n])\n(?!\n)", " ", text)           # a line break in the middle of a sentence -> space
    return re.sub(r"[ \t]+", " ", text).strip()


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_pdf_pages(path: Path) -> list[str]:
    from pypdf import PdfReader
    return [page.extract_text() or "" for page in PdfReader(str(path)).pages]


class LibraryStore:
    def __init__(self, db_path):
        self.db = sqlite3.connect(str(db_path))

    def ingest_folder(self, folder):
        return {"added": [], "updated": [], "unchanged": [], "removed": []}

    def stats(self):
        return {"documents": 0, "chunks": 0}

    def chunks_of(self, name):
        return []
