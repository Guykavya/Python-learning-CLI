def chunk_fixed(text, size, overlap):
    return [text[i:i + size] for i in range(0, len(text), size)]
