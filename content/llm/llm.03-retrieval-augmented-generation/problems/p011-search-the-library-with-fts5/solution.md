## Approach

Two separate injection risks: the **SQL** (solved by parameters: the question is never part of the SQL text) and the **FTS5 query language** (solved by reducing the question to plain words and quoting each one). `OR` between the words gives a forgiving search; BM25 then ranks documents that match more and rarer words higher.

## Code

```python
import re
from dataclasses import dataclass, field

STOPWORDS = frozenset("a an the and or but if of to in on at by for with from as is are was were be been it its this that these those "
                      "i you we they he she my your our their me do does did can could will would should may might have has had not no "
                      "what which who whom when where why how any there here".split())


def fts_search(conn, question, limit=5):
    words = [w for w in re.findall(r"[A-Za-z0-9]+", question) if w.lower() not in STOPWORDS]
    if not words:
        return []
    query = " OR ".join(f'"{w}"' for w in words)
    rows = conn.execute("SELECT doc_id FROM fts WHERE fts MATCH ? ORDER BY bm25(fts) LIMIT ?", (query, limit))
    return [r[0] for r in rows]
```

## Cost

One indexed query.

## Another way

The chapter's store uses exactly this `fts_query` function in front of FTS5, then fuses the keyword ranking with a vector ranking (section 6). FTS5 also supports prefix search (`"warr"*`) and phrase search; offer them only through options you control, never by passing user syntax through.
