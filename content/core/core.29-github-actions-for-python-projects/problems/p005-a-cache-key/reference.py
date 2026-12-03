import hashlib


def cache_key(os_name, python, lock_text):
    digest = hashlib.sha256(lock_text.encode("utf-8")).hexdigest()[:12]
    return f"uv-{os_name}-{python}-{digest}"
