## Hint 1

What does `json.load` do when the same key appears twice in one object? Try it in a shell. If the answer surprises you, which argument of `json.load` lets you look at the key/value pairs **before** they are put into a dict?

## Hint 2

Read the file with `object_pairs_hook=...`: the hook receives a list of `(key, value)` pairs for every JSON object. Raise `ValueError` from it when a key is seen twice. Then go through `data["models"].items()` and check each entry with the rules one after the other. Split the id with `model_id.partition("@")`: it gives `(name, "@" or "", version)` and never raises.

## Hint 3

```text
def no_duplicates(pairs): build a dict, raise ValueError(f"{key!r}: listed twice") when a key repeats
data = json.load(f, object_pairs_hook=no_duplicates)
for model_id, row in data["models"].items():
    name, _, version = model_id.partition("@")
    if not name or not version or version.lower() in ALIASES: raise ValueError(f"{model_id!r}: pin an exact version ...")
    for field in REQUIRED: if field not in row: raise ValueError(f"{model_id!r}: missing {field}")
    convert with float(); check prices >= 0 and tokens_per_s > 0
    registry[model_id] = ModelSpec(...)
```
