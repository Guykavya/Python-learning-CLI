from pathlib import Path

from pypdf import PdfReader


def read_pdf(path):
    reader = PdfReader(str(path))
    pages = [page.extract_text() or "" for page in reader.pages]
    meta = reader.metadata
    title = (meta.title or "").strip() if meta else ""
    return {"title": title or Path(path).stem, "pages": pages}
