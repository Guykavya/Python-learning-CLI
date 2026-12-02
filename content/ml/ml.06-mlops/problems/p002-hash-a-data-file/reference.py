import hashlib


def file_sha256(path, n=16, chunk_size=1 << 20):
    """First n hex characters of the SHA-256 of the file's bytes, read in chunks of chunk_size bytes."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(chunk_size), b""):
            h.update(chunk)
    return h.hexdigest()[:n]
