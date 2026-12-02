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


def chunk_document(doc, strategy="section", size=400, overlap=0, with_title=True):
    return [Chunk(f"{doc['id']}:0", doc["id"], " ".join(t for _, t in doc["sections"]), "", 1, "", {})]
