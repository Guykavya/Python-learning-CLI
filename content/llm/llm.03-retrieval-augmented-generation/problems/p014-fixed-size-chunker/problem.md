# Fixed-size chunker

Chapter section 4.1. Write the chapter's `chunk_fixed(text, size, overlap)`:

- `overlap >= size` raises `ValueError` (the step would not move forward);
- step = `size − overlap`; starting at 0, take `text[start:start + size]`, **strip** it, and keep it; stop as soon as `start + size >= len(text)`, otherwise move `start` forward by the step;
- drop empty chunks (a slice that is only spaces); an empty text gives `[]`.

## Example

```text
chunk_fixed("abcdefghijklmnopqrstuvwxyz", 10, 3)  ->  ["abcdefghij", "hijklmnopq", "opqrstuvwx", "vwxyz"]
```
