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
