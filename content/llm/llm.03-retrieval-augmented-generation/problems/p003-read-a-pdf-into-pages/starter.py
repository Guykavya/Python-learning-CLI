from pathlib import Path

from pypdf import PdfReader


def read_pdf(path):
    reader = PdfReader(str(path))
    return {"title": "", "pages": [p.extract_text() for p in reader.pages if p.extract_text()]}
