import hashlib


def file_sha256(path, n=16, chunk_size=1 << 20):
    """First n hex characters of the SHA-256 of the file's bytes, read in chunks of chunk_size bytes."""
    return ""
