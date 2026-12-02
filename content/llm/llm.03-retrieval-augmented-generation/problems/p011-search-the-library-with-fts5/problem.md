# Search the library with FTS5

Chapter section 3.3. SQLite has BM25 built in: an **FTS5** virtual table and `ORDER BY bm25(fts)`. But FTS5 has its own **query language** (`AND`, `OR`, `NOT`, `NEAR(...)`, `*`, `"phrases"`, `column:`), so passing a user's question straight into `MATCH` raises syntax errors, or worse, changes the meaning.

Write `fts_search(conn, question, limit=5)` for a table created as

```sql
CREATE VIRTUAL TABLE fts USING fts5(text, doc_id UNINDEXED, tokenize = 'porter unicode61');
```

1. Take the words of the question with `re.findall(r"[A-Za-z0-9]+", question)`, drop those whose lowercase form is in `STOPWORDS` (given), and **quote** each remaining word: `"refund"`. Join them with `" OR "`.
2. If no word is left, return `[]` without querying (an empty `MATCH` is an error).
3. Run `SELECT doc_id FROM fts WHERE fts MATCH ? ORDER BY bm25(fts) LIMIT ?` with **parameters** (never build the SQL with the question in it) and return the list of `doc_id`s.

User text can then never be read as an operator, and never raises an `OperationalError`.

## Example

```text
fts_search(conn, "How long is the warranty on tents?")   # query: "long" OR "warranty" OR "tents"   -> ["warranty", ...]
fts_search(conn, 'refund AND NEAR( "* -x')                # query: "refund" OR "NEAR" OR "x"        -> no error
```
