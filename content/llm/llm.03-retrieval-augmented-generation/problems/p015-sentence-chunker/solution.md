## Approach

Group whole sentences greedily up to a size limit. Overlap repeats whole sentences, which keeps the context of a boundary without creating half-sentences. The chapter's measurements: sentence chunks of up to 100 characters reached recall@1 0.96 on the Kestrel questions with no answer cut in two, against 0.71 for blind 100-character chunks.

## Code

```python
import re


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9$-])", text.strip())
    return [p.strip() for p in parts if p.strip()]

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
```

## Cost

`O(sentences)`, plus the joins.

## Another way

Combine with structure: never let a chunk cross a section heading (problem p016). For token budgets, measure `max_chars` in tokens instead.
