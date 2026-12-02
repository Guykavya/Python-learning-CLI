## Approach

Both rules are one-liners once the label is trusted. The label is set by **your** code at the moment the text enters the context (a retrieved passage is `document`, a tool's output is `tool`, what the signed-in customer typed is `user`), so a hostile text cannot give itself a better label. `tainted` only looks at labels. `args_from_user` looks at the values, but only inside the typed text, and only as whole tokens, so that `O-100` cannot borrow its legitimacy from `O-1001`.

## Code

```python
def tainted(items):
    return any(item.source in ("document", "tool") for item in items)

def _appears(value, text):
    value = str(value).strip()
    if not value:
        return False
    return re.search(r"(?<![\w-])" + re.escape(value) + r"(?![\w-])", text, re.IGNORECASE) is not None

def args_from_user(args, items):
    typed = [item.text for item in items if item.source == "user"]
    return all(any(_appears(value, text) for text in typed) for value in args.values())
```

## Cost

`O(arguments x typed text)`; the labels are free.

## Another way

Track provenance on the **values** instead of on the whole context: every string carries a label, and a value built from several strings gets the worst label. That is more precise (a context with one document in it still lets typed values through) and much more work; the chapter's blunt version is a good first step, and section 4.1 shows its cost (the legitimate "email me the status" request is blocked when an order note is present).
