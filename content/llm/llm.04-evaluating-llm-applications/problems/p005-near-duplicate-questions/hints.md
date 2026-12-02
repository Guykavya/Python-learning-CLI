## Hint 1

Two nested loops give each unordered pair once (`for i, a in enumerate(cases): for b in cases[i+1:]`). Jaccard needs the word **sets**; guard the division. For the second function, first collect the facts the hand cases already cover.

## Hint 2

```text
seen = {(c.gold_doc, c.gold_phrase) for c in hand if c.answerable}
kept = [c for c in synthetic if not (c.answerable and (c.gold_doc, c.gold_phrase) in seen)];  removed = the others
```
