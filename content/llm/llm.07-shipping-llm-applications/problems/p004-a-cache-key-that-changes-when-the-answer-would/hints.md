## Hint 1

Two questions that differ only by capital letters, extra spaces or a question mark should be **one** cache entry. Which single regular expression turns a sentence into its list of "words" and throws everything else away? Which characters must it keep so that `$75` and `2.9` survive?

## Hint 2

`normalise_question` is `" ".join(re.findall(PATTERN, q.lower()))`. For the key, collect the five parts in a list in the order given, turn the list into text, and hash the text. Think about what could go wrong if you glue the parts with a separator that can also appear inside a part.

## Hint 3

```text
normalise_question(q):  return " ".join(re.findall(r"[a-z0-9$.\-]+", q.lower()))
cache_key(...):         parts = [scope, model_id, prompt_version, index_version, normalise_question(question)]
                        text  = json.dumps(parts)                      # quotes protect the boundaries
                        return hashlib.sha256(text.encode("utf-8")).hexdigest()
```
