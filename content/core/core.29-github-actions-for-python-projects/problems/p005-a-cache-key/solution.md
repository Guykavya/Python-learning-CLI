## Approach

A key is a fingerprint of everything the cached folder depends on. The lock file stands for "the exact packages", so its
SHA-256 digest is part of the key; twelve hex characters (48 bits) are plenty to tell two lock files apart in one
repository, and keep the key short. The OS and the Python version are in the key because the installed files differ per
platform and per interpreter.

## Code

```python
import hashlib


def cache_key(os_name, python, lock_text):
    digest = hashlib.sha256(lock_text.encode("utf-8")).hexdigest()[:12]
    return f"uv-{os_name}-{python}-{digest}"
```

## Complexity

O(n) in the size of the lock file.

## Another way

GitHub's own `hashFiles('uv.lock')` expression computes a hash of one or more files inside a workflow, and
`actions/cache` takes a `key` and a list of `restore-keys` (older keys to fall back on). With `astral-sh/setup-uv`, the
option `enable-cache: true` builds a key from the lock file for you. The idea is the same: **the key is a
fingerprint**, so a changed lock file means a fresh cache.
