import hashlib  # noqa: F401


def cache_key(os_name, python, lock_text):
    """'uv-<os>-<python>-<first 12 hex chars of the sha256 of the UTF-8 lock text>'"""
    # TODO: bytes = lock_text.encode("utf-8"); digest = hashlib.sha256(...).hexdigest()[:12]
    return ""
