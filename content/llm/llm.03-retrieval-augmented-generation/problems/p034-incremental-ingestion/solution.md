## Approach

A content hash is a cheap and exact "has this file changed?" test, independent of timestamps (which copying can reset). Each file's update is one transaction: a crash never leaves a document half replaced. Deletions are found by comparing what the database knows with what the folder holds.

## Code

```python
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


SCHEMA = """
CREATE TABLE IF NOT EXISTS docs (path TEXT PRIMARY KEY, sha256 TEXT NOT NULL, title TEXT, pages INTEGER);
CREATE TABLE IF NOT EXISTS chunks (id TEXT PRIMARY KEY, path TEXT NOT NULL, page INTEGER, text TEXT);
"""


class LibraryStore:
    def __init__(self, db_path):
        self.db = sqlite3.connect(str(db_path))
        self.db.executescript(SCHEMA)

    def ingest_folder(self, folder):
        folder = Path(folder)
        report = {"added": [], "updated": [], "unchanged": [], "removed": []}
        known = dict(self.db.execute("SELECT path, sha256 FROM docs"))
        files = sorted(folder.glob("*.pdf"))
        for f in files:
            digest = file_sha256(f)
            if known.get(f.name) == digest:
                report["unchanged"].append(f.name)
                continue
            pages = read_pdf_pages(f)
            with self.db:
                self._delete(f.name)
                self.db.execute("INSERT INTO docs VALUES (?, ?, ?, ?)", (f.name, digest, f.stem, len(pages)))
                for page, text in enumerate(pages, start=1):
                    text = clean_text(text)
                    if text:
                        self.db.execute("INSERT INTO chunks VALUES (?, ?, ?, ?)", (f"{f.name}:{page}", f.name, page, text))
            report["updated" if f.name in known else "added"].append(f.name)
        for gone in sorted(set(known) - {f.name for f in files}):
            with self.db:
                self._delete(gone)
            report["removed"].append(gone)
        return report

    def _delete(self, name):
        self.db.execute("DELETE FROM chunks WHERE path = ?", (name,))
        self.db.execute("DELETE FROM docs WHERE path = ?", (name,))

    def stats(self):
        one = lambda sql: self.db.execute(sql).fetchone()[0]
        return {"documents": one("SELECT COUNT(*) FROM docs"), "chunks": one("SELECT COUNT(*) FROM chunks")}

    def chunks_of(self, name):
        return [tuple(r) for r in self.db.execute("SELECT page, text FROM chunks WHERE path = ? ORDER BY page", (name,))]
```

## Cost

Hashing every file on each run (fast); reading and chunking only the new and changed ones.

## Another way

The chapter's store does the same and also maintains the FTS5 keyword index and the LSA vectors (rebuilt after any change), removes running headers across all newly read pages, and infers the document type and year from the file name. Large systems hash per page or per section, so a one-word edit re-embeds only what changed.
