## Hint 1

Do not try to escape the operators one by one; keep only plain words (letters and digits) and wrap each in double quotes. Inside double quotes FTS5 treats text as a phrase, not as syntax. What must happen when no word is left?

## Hint 2

```text
words = [w for w in re.findall(r"[A-Za-z0-9]+", question) if w.lower() not in STOPWORDS]
if not words: return [];  query = " OR ".join(f'"{w}"' for w in words)
conn.execute("SELECT doc_id FROM fts WHERE fts MATCH ? ORDER BY bm25(fts) LIMIT ?", (query, limit))
```
