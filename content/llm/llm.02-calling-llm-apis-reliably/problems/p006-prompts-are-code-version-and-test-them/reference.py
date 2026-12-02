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
