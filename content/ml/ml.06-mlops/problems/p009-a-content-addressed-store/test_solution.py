import hashlib
import os

import pytest

from solution import ContentStore


def objects(root):
    return sorted(p for p in root.rglob("*") if p.is_file())


def test_the_store_folder_is_created(tmp_path):
    ContentStore(tmp_path / "a" / "b" / "store")
    assert (tmp_path / "a" / "b" / "store").is_dir(), "The constructor must create root, with its parent folders."


def test_put_returns_the_sha256_and_stores_the_bytes_under_it(tmp_path):
    f = tmp_path / "v1.csv"
    f.write_bytes(b"a,b\n1,2\n")
    store = ContentStore(tmp_path / "store")
    h = store.put(f)
    assert h == hashlib.sha256(b"a,b\n1,2\n").hexdigest(), "put must return the full 64-character SHA-256 hex digest of the file bytes."
    target = tmp_path / "store" / h[:2] / h[2:]
    assert target.read_bytes() == b"a,b\n1,2\n", "The object lives at root/<first 2 characters>/<the other 62>."


def test_same_content_is_stored_once_under_any_file_name(tmp_path):
    a, b = tmp_path / "a.csv", tmp_path / "other_name.txt"
    a.write_bytes(b"same bytes")
    b.write_bytes(b"same bytes")
    store = ContentStore(tmp_path / "store")
    assert store.put(a) == store.put(b), "The hash depends on the content only, not on the file name."
    assert len(objects(tmp_path / "store")) == 1, "The same content must be stored once: one object, not two."


def test_different_content_gets_a_different_hash_and_a_second_object(tmp_path):
    a, b = tmp_path / "x.csv", tmp_path / "y.csv"
    a.write_bytes(b"version 1")
    b.write_bytes(b"version 2")
    store = ContentStore(tmp_path / "store")
    assert store.put(a) != store.put(b), "One changed byte must give another hash."
    assert len(objects(tmp_path / "store")) == 2, "Two different contents are two objects."


def test_an_existing_object_is_not_rewritten(tmp_path):
    f = tmp_path / "x.csv"
    f.write_bytes(b"payload")
    store = ContentStore(tmp_path / "store")
    h = store.put(f)
    target = tmp_path / "store" / h[:2] / h[2:]
    os.utime(target, (1_000_000, 1_000_000))
    store.put(f)
    assert target.stat().st_mtime == 1_000_000, "put must check whether the object exists and skip the copy; you rewrote the stored file."


def test_get_restores_the_bytes_after_the_original_is_gone(tmp_path):
    f = tmp_path / "v1.csv"
    f.write_bytes(bytes(range(256)) * 10)
    store = ContentStore(str(tmp_path / "store"))
    h = store.put(str(f))
    f.unlink()
    store.get(h, str(tmp_path / "restored.csv"))
    assert (tmp_path / "restored.csv").read_bytes() == bytes(range(256)) * 10, "get(h, dest) must copy the stored bytes to dest (str paths too)."


def test_unknown_hash_raises_key_error_with_the_hash(tmp_path):
    store = ContentStore(tmp_path / "store")
    bad = "ab" + "0" * 62
    with pytest.raises(KeyError) as err:
        store.get(bad, tmp_path / "x")
    assert bad in str(err.value), "Put the missing hash in the KeyError message."
    assert not (tmp_path / "x").exists(), "Nothing may be written to dest when the hash is unknown."


def test_a_second_store_object_on_the_same_root_sees_the_data(tmp_path):
    f = tmp_path / "x.csv"
    f.write_bytes(b"persistent")
    h = ContentStore(tmp_path / "store").put(f)
    ContentStore(tmp_path / "store").get(h, tmp_path / "back.csv")
    assert (tmp_path / "back.csv").read_bytes() == b"persistent", "The store is the folder on disk, not data kept in the object."
