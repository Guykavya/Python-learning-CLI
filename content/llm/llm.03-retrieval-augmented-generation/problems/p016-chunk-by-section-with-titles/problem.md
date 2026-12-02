# Chunk by section, with titles

Chapter sections 4.1 and 4.2. Real documents have structure: sections with headings. A chunk that knows its document title and section heading can be found by a question that names the product, even when the chunk's text does not. Write the chapter's `chunk_document(doc, strategy="section", size=400, overlap=0, with_title=True)`. `starter.py` gives `split_sentences`, `chunk_fixed`, `chunk_sentences` and the `Chunk` dataclass.

`doc` is a dict `{"id", "title", "type", "year", "sections": [(heading, text), ...]}`; section number `k` (starting at 1) counts as **page** `k`.

- `meta = {"title": ..., "type": ..., "year": ...}`;
- `strategy == "fixed"`: join all section texts with `" "` and cut with `chunk_fixed(whole, size, overlap)`; every piece has heading `""` and page 1;
- otherwise, for each section: `"section"` keeps the section text as **one** piece if `len(text) <= size`, else (and always for `"sentence"`) cut it with `chunk_sentences(text, size, overlap)`; pieces keep the section's heading and page;
- piece number `i` (over the whole document, from 0) becomes `Chunk(id=f"{doc_id}:{i}", doc_id, text, index_text, page, heading, meta)` with `index_text = f"{title}. {heading}. {text}"` when `with_title`, else `text`.

The reader is shown `text`; the indexes see `index_text`.

**The library in these problems is fictional** (the chapter's Kestrel Outdoor Gear documents and small documents written for the tests). No model is called: answers come from the chapter's extractive answerer or from **scripted** replies written by the course.
