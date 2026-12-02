## Approach

Treat a prompt like any other code artefact: a named, versioned source; a pure render function with strict inputs; and a fingerprint (the hash of the exact text) that you log with each request, so a bad answer can be traced to the precise prompt that produced it.

## Code

```python
import hashlib
import string


def render_prompt(registry, version, **fields):
    if version not in registry:
        raise KeyError(f"unknown prompt version {version!r}; known: {', '.join(sorted(registry))}")
    template = registry[version]
    needed = {name for _, name, _, _ in string.Formatter().parse(template) if name}
    missing = sorted(needed - set(fields))
    extra = sorted(set(fields) - needed)
    if missing:
        raise ValueError(f"missing field(s) for {version}: {', '.join(missing)}")
    if extra:
        raise ValueError(f"unexpected field(s) for {version}: {', '.join(extra)}")
    text = template.format(**fields)
    return {"version": version, "text": text, "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()}
```

## Cost

`O(len(template))`.

## Another way

Store templates in files under version control and load them into the registry; add a unit test per template that renders it with sample fields and checks the size in tokens. What you **cannot** test without a model is the quality of the answers: that needs an evaluation set (llm.04).
