## Hint 1

`PdfReader(path).pages` is a list of page objects; `extract_text()` may return an empty string (or `None` in some versions). `reader.metadata` may be `None`, and its `title` may be `None` or empty. Which of these cases need a fallback?

## Hint 2

```text
pages = [page.extract_text() or "" for page in reader.pages]
title = (meta.title or "").strip() if meta else "";  return {"title": title or Path(path).stem, "pages": pages}
```
