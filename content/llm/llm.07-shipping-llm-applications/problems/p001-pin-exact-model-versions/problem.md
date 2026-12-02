# Pin exact model versions

Chapter section 2.1. A model is a **pinned, versioned dependency**: an id, an **exact version**, a price and a speed. The names `latest` or `stable` mean "whatever the provider decides today", which is how a service changes behaviour overnight with no commit to blame. The chapter keeps its models in a registry file and **refuses** an alias when it loads it.

`starter.py` gives you the `ModelSpec` dataclass of the chapter (illustrative prices, dollars per million tokens). Write `load_registry(path)`. It reads a **JSON** registry file and returns `{model_id: ModelSpec}` in file order.

The file looks like this (the same shape as the chapter's `models.toml`, written as JSON):

```json
{"models": {
  "kestrel-chat@2025-01-15": {"price_in_per_m": 1.0, "price_out_per_m": 5.0, "ttft_s": 0.40, "tokens_per_s": 60, "behaviour": "v1"},
  "kestrel-mini@2025-02-01": {"price_in_per_m": 0.2, "price_out_per_m": 1.0, "ttft_s": 0.15, "tokens_per_s": 120}
}}
```

Rules. Every refusal is a `ValueError`, and **its message names the entry** (its model id exactly as written in the file) so that an operator can find the line:

- the id must be `name@version` with a non-empty name and a non-empty version, and the version, compared in lower case, must not be `latest`, `stable` or `default`;
- every id may appear only once. Careful: `json.load` silently keeps the **last** of two equal keys. Detect the duplicate while the file is parsed (the `object_pairs_hook` argument of `json.load`), and name the duplicated id;
- all four numbers `price_in_per_m`, `price_out_per_m`, `ttft_s`, `tokens_per_s` must be present. A missing one raises an error whose message contains the id **and** the field name;
- prices must not be negative and `tokens_per_s` must be above 0 (a speed of 0 would divide by zero when a latency is computed). The message contains the id and the field name;
- `behaviour` is optional and defaults to `"v1"`;
- numbers are converted with `float(...)`.

`ModelSpec.id` is `f"{name}@{version}"`; a model id is split at the **first** `@`.

## Example

```python
registry = load_registry("models.json")
registry["kestrel-chat@2025-01-15"].price_out_per_m     # 5.0
list(registry)                                          # ['kestrel-chat@2025-01-15', 'kestrel-mini@2025-02-01']
load_registry("bad.json")                               # ValueError: 'kestrel-chat@latest': pin an exact version, not an alias
```
