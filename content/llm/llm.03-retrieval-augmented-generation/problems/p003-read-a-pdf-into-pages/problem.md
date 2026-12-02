# Read a PDF into pages

Chapter section 2.1. Use `pypdf` to read a PDF file. Write `read_pdf(path)` returning `{"title": title, "pages": [page texts]}`:

- `pages`: one string per page, **in order**, from `page.extract_text()`; a page with no text becomes `""` (never drop it: page numbers in citations must stay right);
- `title`: the PDF's metadata title (`PdfReader(path).metadata.title`), stripped; if there is no metadata or the title is empty, use the file's **stem** (`Path(path).stem`, the name without `.pdf`).

`path` may be a string or a `pathlib.Path`.

The tests build small PDFs with the chapter's `make_pdf(pages, title)` (a tiny PDF writer, in `conftest.py`) and write them to a temporary folder.

## Example

```text
make_pdf([["Refund policy", "Returns within 30 days."], ["Page two"]], title="Returns")
-> {"title": "Returns", "pages": ["Refund policy\nReturns within 30 days.\n", "Page two\n"]}   (pypdf's exact text)
```
