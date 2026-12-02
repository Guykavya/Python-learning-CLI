import hashlib
import string


def render_prompt(registry, version, **fields):
    text = registry[version].format(**fields)
    return {"version": version, "text": text, "sha256": ""}
