# A cache key that changes when the answer would

Chapter section 3.1. A response cache is only as good as its **key**. If the key leaves out something that can change the answer, the cache serves a wrong answer with full confidence; if it includes something that does not matter (an extra space), it misses questions it could have answered. Put **everything that can change the answer** in the key, and invalidation mostly solves itself: change a part and the old entry is simply never found again.

For the Kestrel service the answer depends on: the **question** (normalised), the **scope** (is the answer the same for everyone, `public`, or personal, `user:ana`), the **model id** (a new model answers differently), the **prompt version** and the **index version** (new documents mean new answers).

Write two functions.

**`normalise_question(q)`** returns the question in a canonical form: lower-case it, take every run of the characters `a-z`, `0-9`, `$`, `.` and `-` as a word (`re.findall(r"[a-z0-9$.\-]+", ...)`), and join the words with one space. So `"  How LONG do I have to return an unused item??  "` becomes `"how long do i have to return an unused item"`. Everything else (spaces, tabs, newlines, `?`, `!`, `,`, `'`) only separates words. A dot **is** part of a word (so that `2.9` stays one number), which means `item.` and `item` are different words: that is the chapter's rule, keep it.

**`cache_key(question, *, scope, model_id, prompt_version, index_version)`** returns the SHA-256 hex digest (64 characters) of this text, encoded as UTF-8:

```python
json.dumps([scope, model_id, prompt_version, index_version, normalise_question(question)])
```

Why a JSON list and not `"|".join(parts)`? With a plain join, scope `"a|b"` with model `"c"` and scope `"a"` with model `"b|c"` produce the **same** text: two different situations share one cache entry. JSON quotes every part, so the boundaries cannot be confused. The hash makes the key a fixed size, whatever the question length.

## Example

```python
base = dict(scope="public", model_id="kestrel-chat@2025-01-15", prompt_version="p1", index_version="idx-1")
k = cache_key("How long do I have to return an unused item?", **base)
k == cache_key("  how long do i have to return an   unused item", **base)      # True: same question, same key
k == cache_key("How long do I have to return an unused item?", **{**base, "index_version": "idx-2"})   # False
len(k)                                                                         # 64
```
