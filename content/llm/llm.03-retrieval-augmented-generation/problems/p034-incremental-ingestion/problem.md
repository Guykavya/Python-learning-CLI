# Incremental ingestion

Chapter section 8.2. A library changes: files are added, edited and deleted. Re-reading everything on every run is slow; reading nothing new is wrong. Use a **content hash** to decide. `starter.py` gives `clean_text`, `file_sha256(path)` and `read_pdf_pages(path)` (pypdf, one string per page). Write `LibraryStore(db_path)`:

- the constructor opens (or creates) the SQLite file and the tables
  `docs(path TEXT PRIMARY KEY, sha256 TEXT NOT NULL, title TEXT, pages INTEGER)` and
  `chunks(id TEXT PRIMARY KEY, path TEXT NOT NULL, page INTEGER, text TEXT)`;
- `ingest_folder(folder)` looks at every `*.pdf` in the folder (sorted by name; `path` in the tables is the **file name**) and returns `{"added": [...], "updated": [...], "unchanged": [...], "removed": [...]}` (file names, sorted):
  - same hash as stored → **unchanged** (the file is not even read);
  - new file → **added**; known file with a different hash → **updated**: delete its old chunks and row, then insert the new ones;
  - for an added or updated file: read the pages; insert the `docs` row (title = the file's stem, `pages` = number of pages) and **one chunk per non-empty page** after `clean_text`, with `id = f"{name}:{page}"` and the **real page number** (1-based; an empty page is skipped but keeps its number);
  - a file stored in the database but no longer in the folder → **removed**: delete its row and its chunks;
  - each file's changes happen in **one transaction** (`with self.db:`);
- `stats()` → `{"documents": n, "chunks": m}`; `chunks_of(name)` → list of `(page, text)` in page order.

Running `ingest_folder` twice in a row must change nothing the second time. The data survives closing and reopening the database file.

**The library in these problems is fictional** (the chapter's Kestrel Outdoor Gear documents and small documents written for the tests). No model is called: answers come from the chapter's extractive answerer or from **scripted** replies written by the course.
