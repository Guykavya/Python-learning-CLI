## Approach

Structure first, size second: a section is the natural unit of meaning, so it stays whole when it fits and is split by sentences when it does not. Keeping `text` (for the reader) apart from `index_text` (for search) lets the index see the title and heading without changing what the user is shown.

## Code

```python
import re
from dataclasses import dataclass, field


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9$-])", text.strip())
    return [p.strip() for p in parts if p.strip()]

@dataclass(frozen=True)
class Chunk:
    id: str
    doc_id: str
    text: str                      # what the reader and the model see
    index_text: str                # what the indexes see (may add the title for context)
    page: int = 1
    heading: str = ""
    meta: dict = field(default_factory=dict, compare=False, hash=False)


def chunk_fixed(text: str, size: int, overlap: int) -> list[str]:
    """Cut every `size` characters with `overlap` characters shared between neighbours. Blind to sentences."""
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    step, out, start = size - overlap, [], 0
    while start < len(text):
        out.append(text[start:start + size].strip())
        if start + size >= len(text):
            break
        start += step
    return [c for c in out if c]

def chunk_sentences(text: str, max_chars: int, overlap_sentences: int = 0) -> list[str]:
    """Group whole sentences up to max_chars; neighbours may share their last sentences."""
    sentences, chunks, current = split_sentences(text), [], []
    for s in sentences:
        if current and len(" ".join(current + [s])) > max_chars:
            chunks.append(" ".join(current))
            current = current[len(current) - overlap_sentences:] if overlap_sentences else []
        current.append(s)
    if current:
        chunks.append(" ".join(current))
    return chunks

def chunk_document(doc: dict, strategy: str = "section", size: int = 400, overlap: int = 0, with_title: bool = True) -> list[Chunk]:
    """Turn a document {id, title, type, year, sections:[(heading, text)]} into chunks.
    strategy: 'fixed' (blind cuts over the whole text), 'sentence' (whole sentences up to `size` characters per section),
    'section' (one chunk per section, split by sentences only if longer than `size`)."""
    meta = {"title": doc["title"], "type": doc["type"], "year": doc["year"]}
    pieces: list[tuple[str, str, int]] = []                         # (heading, text, page)
    if strategy == "fixed":
        whole = " ".join(text for _, text in doc["sections"])
        pieces = [("", t, 1) for t in chunk_fixed(whole, size, overlap)]
    else:
        for page, (heading, text) in enumerate(doc["sections"], start=1):
            parts = [text] if (strategy == "section" and len(text) <= size) else chunk_sentences(text, size, overlap)
            pieces += [(heading, p, page) for p in parts]
    return [Chunk(f"{doc['id']}:{i}", doc["id"], text, f"{doc['title']}. {heading}. {text}" if with_title else text, page, heading, meta)
            for i, (heading, text, page) in enumerate(pieces)]
```

## Cost

`O(document length)`.

## Another way

The chapter measured the effect of the title: for questions that name a product, recall@1 went from 0.00 without titles to 0.67 with them, because "The fly has a waterproof rating of 5000 mm." never names the tent. Other ways to add context: a one-sentence summary of the document, or the parent section's text (parent-document retrieval).
