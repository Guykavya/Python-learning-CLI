## Hint 1

Keep the chapter's split as step 1. Then walk the pieces: before appending a piece, look at the **last word** of the previous output item. If that word is an abbreviation, the split was wrong.

## Hint 2

```text
parts = [p.strip() for p in re.split(...) if p.strip()]
for p in parts: if out and out[-1].split()[-1] in ABBREVIATIONS: out[-1] += " " + p  else: out.append(p)
```
