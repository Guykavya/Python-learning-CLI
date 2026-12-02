## Approach

Boilerplate is defined by **repetition across pages**, not by content: anything that appears on most pages is layout, not information. Masking digits makes page numbers identical, which is the one variation boilerplate usually has.

## Code

```python
import re

def remove_repeated_lines(pages: list[str], min_fraction: float = 0.6) -> list[str]:
    """Drop lines (headers, footers, page numbers) that appear on most pages. Digits are ignored when comparing, so
    'Page 3' and 'Page 4' count as the same line (and so would two real lines that differ only in a number: a known risk)."""
    if len(pages) < 3:
        return pages
    counts: dict[str, int] = {}
    for page in pages:
        for line in {l.strip() for l in page.splitlines() if l.strip()}:
            counts[re.sub(r"\d+", "#", line)] = counts.get(re.sub(r"\d+", "#", line), 0) + 1
    boiler = {line for line, c in counts.items() if c / len(pages) >= min_fraction}
    return ["\n".join(l for l in page.splitlines() if re.sub(r"\d+", "#", l.strip()) not in boiler) for page in pages]
```

## Cost

`O(total number of lines)`.

## Another way

PDF libraries can report the position of each line; text in the top or bottom margin is a strong boilerplate signal. The digit mask has a known risk the chapter mentions: two real lines that differ only in a number ("Weight 2.9 kg" / "Weight 3.1 kg") count as the same line, and on enough pages they would be removed.
