import hashlib
import random
import tracemalloc

import pytest

from solution import file_sha256


def reference(data, n=16):
    return hashlib.sha256(data).hexdigest()[:n]


@pytest.fixture
def big(tmp_path):
    data = random.Random(0).randbytes(3_000_000)
    p = tmp_path / "big.bin"
    p.write_bytes(data)
    return p, data


def test_matches_hashlib_on_a_3_mb_file(big):
    p, data = big
    assert file_sha256(p) == reference(data), "The digest differs from hashlib.sha256 of the whole file: feed every chunk to h.update() and return h.hexdigest()[:n]."


def test_first_n_characters(big):
    p, data = big
    assert file_sha256(p, n=8) == reference(data, 8), "n is the number of hex characters to keep: h.hexdigest()[:n]."
    assert file_sha256(p, n=64) == reference(data, 64), "n=64 must return the whole 64-character digest."


@pytest.mark.parametrize("chunk_size", [1, 7, 4096, 3_000_000, 5_000_000])
def test_any_chunk_size_gives_the_same_digest(tmp_path, chunk_size):
    data = random.Random(1).randbytes(20_000) if chunk_size < 100_000 else random.Random(1).randbytes(3_000_000)
    p = tmp_path / "x.bin"
    p.write_bytes(data)
    assert file_sha256(p, chunk_size=chunk_size) == reference(data), f"chunk_size={chunk_size} changed the digest: the last, shorter chunk must be hashed too, and no chunk may be skipped or repeated."


def test_chunk_size_is_really_used(tmp_path):
    p = tmp_path / "x.bin"
    p.write_bytes(b"abcdefghij" * 100)
    sizes = []

    class Spy:
        def __init__(self, f):
            self.f = f

        def read(self, size=-1):
            sizes.append(size)
            return self.f.read(size)

        def __enter__(self):
            return self

        def __exit__(self, *a):
            self.f.close()

        def __iter__(self):
            raise AssertionError("read the file with read(chunk_size), not by iterating lines")

    import solution
    real_open = open
    solution.open = lambda path, mode="r", *a, **k: Spy(real_open(path, mode, *a, **k))
    try:
        file_sha256(p, chunk_size=64)
    finally:
        del solution.open
    assert all(s == 64 for s in sizes), f"Read the file with f.read(chunk_size) so that memory stays small; the read sizes were {sorted(set(sizes))}."


def test_empty_file(tmp_path):
    p = tmp_path / "empty"
    p.write_bytes(b"")
    assert file_sha256(p) == reference(b""), "An empty file still has a hash (the hash of no bytes)."


def test_str_and_path_are_both_accepted(tmp_path):
    p = tmp_path / "x.csv"
    p.write_bytes(b"a,b\n1,2\n")
    assert file_sha256(str(p)) == file_sha256(p) == reference(b"a,b\n1,2\n"), "Accept both str and Path."


def test_line_endings_change_the_hash(tmp_path):
    lf, crlf = tmp_path / "lf.csv", tmp_path / "crlf.csv"
    lf.write_bytes(b"a,b\n1,2\n")
    crlf.write_bytes(b"a,b\r\n1,2\r\n")
    assert file_sha256(lf) != file_sha256(crlf), "LF and CRLF files are different bytes. Open the file in binary mode ('rb'); text mode translates line endings."


def test_memory_stays_small(tmp_path):
    p = tmp_path / "six.bin"
    p.write_bytes(random.Random(2).randbytes(6_000_000))
    tracemalloc.start()
    try:
        file_sha256(p)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert peak < 3_000_000, f"Peak memory was {peak / 1e6:.1f} MB for a 6 MB file: you read the whole file at once. Read chunk_size bytes at a time."
