## Hint 1

Start with a guess: `cut = len(text) - limit`. Build the marker for that guess; now you know how many characters you can keep. Does that change `cut`? When can the number of digits change, and how many rounds can that take?

## Hint 2

```text
cut = len(text) - limit
repeat a few times:
    keep = limit - len(marker(cut))
    new_cut = len(text) - keep
    stop if new_cut == cut; else cut = new_cut
keep = limit - len(marker(cut)); if keep < 2: return text[:limit]
head = text[:(keep + 1) // 2]; tail = text[len(text) - keep // 2:]
return head + marker(len(text) - len(head) - len(tail)) + tail
```
