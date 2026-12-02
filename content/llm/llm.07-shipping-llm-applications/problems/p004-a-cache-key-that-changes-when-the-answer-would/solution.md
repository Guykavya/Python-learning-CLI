## Approach

The key must answer one question: *is the old answer still the right answer?* So it holds every input of the answer. The question goes in **normalised**, so that harmless differences (case, spacing, punctuation) do not split the cache, while the model id, prompt version, index version and scope go in unchanged, so that any real change makes the old entry unreachable. Nothing has to be deleted when you re-index or switch model: the new key is simply new.

Hashing the JSON text gives a fixed-size, safe key. JSON is the right joiner because it **quotes** each part: `["a|b", "c"]` and `["a", "b|c"]` are different texts, which a `"|".join` cannot promise.

## Code

```python
def normalise_question(q):
    return " ".join(re.findall(r"[a-z0-9$.\-]+", q.lower()))


def cache_key(question, *, scope, model_id, prompt_version, index_version):
    parts = [scope, model_id, prompt_version, index_version, normalise_question(question)]
    return hashlib.sha256(json.dumps(parts).encode("utf-8")).hexdigest()
```

## Complexity

`O(length of the question)` for the regular expression and the hash. The key is always 64 characters, so memory per entry does not depend on how long users type.

## Another way

Skip the hash and keep the readable joined string (the chapter does: `public|kestrel-chat@2025-01-15|p1|idx-1|how long ...`). It is easier to debug in a log, but its length is unbounded (a user can send 500 characters) and it needs a separator that cannot occur in any part. Another approach to staleness is to **version the cache** (a counter in a separate key that you bump) instead of putting versions in every key; it is simpler to clear, but it forgets everything at once.
