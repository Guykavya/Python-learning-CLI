## Approach

Keep the page structure exactly: citations later say "page 3", so a dropped empty page would shift every number after it. A title from metadata is better than a file name, and a file name is better than nothing.

## Code

```python
from pathlib import Path

from pypdf import PdfReader


def read_pdf(path):
    reader = PdfReader(str(path))
    pages = [page.extract_text() or "" for page in reader.pages]
    meta = reader.metadata
    title = (meta.title or "").strip() if meta else ""
    return {"title": title or Path(path).stem, "pages": pages}
```

## Cost

Proportional to the size of the PDF.

## Another way

Scanned PDFs contain images, not text: `extract_text()` returns nothing and you need OCR (for example Tesseract). Tables and two-column layouts often come out in a strange order; check a sample of every new document source by eye before trusting the extraction.
