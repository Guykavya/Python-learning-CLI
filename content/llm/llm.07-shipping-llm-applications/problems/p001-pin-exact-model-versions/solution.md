## Approach

The loader is a gatekeeper: nothing reaches the service unless every entry is an exact, complete, plausible model. Each check raises `ValueError` with the **model id in the message**, because the person reading the error at 3 a.m. has a file with fifty entries and needs to know which one to open.

Two details are easy to miss. `json.load` accepts two equal keys without complaint and keeps the last one, so a copy-paste mistake would silently replace a price: the hook `object_pairs_hook` sees the pairs first and can refuse the file. And `str.partition("@")` never raises, which makes the "no `@`" and "empty version" cases one `if`.

## Code

```python
def _no_duplicates(pairs):
    seen = {}
    for key, value in pairs:
        if key in seen:
            raise ValueError(f"{key!r}: listed twice in the registry")
        seen[key] = value
    return seen


def load_registry(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f, object_pairs_hook=_no_duplicates)
    registry = {}
    for model_id, row in data["models"].items():
        name, _, version = model_id.partition("@")
        if not name or not version or version.lower() in ALIASES:
            raise ValueError(f"{model_id!r}: pin an exact version, not an alias")
        for field in REQUIRED:
            if field not in row:
                raise ValueError(f"{model_id!r}: missing {field}")
        values = {field: float(row[field]) for field in REQUIRED}
        if values["price_in_per_m"] < 0 or values["price_out_per_m"] < 0:
            raise ValueError(f"{model_id!r}: a price must not be negative")
        if values["tokens_per_s"] <= 0:
            raise ValueError(f"{model_id!r}: tokens_per_s must be above 0")
        registry[model_id] = ModelSpec(name, version, values["price_in_per_m"], values["price_out_per_m"],
                                       values["ttft_s"], values["tokens_per_s"], row.get("behaviour", "v1"))
    return registry
```

## Complexity

One pass over the file: `O(n)` for `n` entries, `O(1)` extra work per entry.

## Another way

Validate with a schema library (pydantic, as the FastAPI service does for requests): one model class gives the missing-field and type errors for free. The duplicate-key check still needs the `object_pairs_hook`, because the parsed dict no longer remembers that a key was repeated. The chapter keeps the registry in TOML, where a duplicate key is a syntax error that `tomllib` reports itself.
