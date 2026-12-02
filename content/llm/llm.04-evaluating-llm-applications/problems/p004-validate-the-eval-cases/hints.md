## Hint 1

Build a lookup from document id to its lower-cased text first. Then check each case in the order given; a few checks are exclusive (`elif`), others are independent. Why does the "gold phrase not found" check need the **gold document's** text, not all texts?

## Hint 2

```text
text_of = {d["id"]: " ".join(texts).lower()};  seen = set()
per case: duplicate id; empty question / missing "?"; if answerable: missing fields / unknown doc / phrase not in doc; elif has gold: "must not have a gold answer"
```
