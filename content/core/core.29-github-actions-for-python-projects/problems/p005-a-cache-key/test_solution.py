import hashlib
import re

from solution import cache_key

LOCK = 'version = 1\n[[package]]\nname = "ruff"\nversion = "0.17.6"\n'


def digest12(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def test_exact_format():
    got = cache_key("linux", "3.13", LOCK)
    want = "uv-linux-3.13-" + digest12(LOCK)
    assert got == want, f"Got {got!r}, expected {want!r}. Format: uv-<os>-<python>-<first 12 hex chars of sha256 of the UTF-8 lock text>."


def test_chapter_values():
    got = cache_key("linux", "3.13", LOCK)
    assert got == "uv-linux-3.13-71070ce6ea62", f"Got {got!r}. The chapter's run printed uv-linux-3.13-71070ce6ea62 for this lock text."


def test_same_inputs_same_key():
    assert cache_key("linux", "3.13", LOCK) == cache_key("linux", "3.13", LOCK), "The same inputs must give the same key (no time, no random)."


def test_one_changed_byte_changes_the_key():
    other = LOCK.replace("0.17.6", "0.17.7")
    a, b = cache_key("linux", "3.13", LOCK), cache_key("linux", "3.13", other)
    assert a != b, "A changed lock file must give a different key, or the cache would serve old packages."
    assert b.endswith(digest12(other)), f"Got {b!r}. The last part must be the digest of the NEW lock text."


def test_os_and_python_are_part_of_the_key():
    base = cache_key("linux", "3.13", LOCK)
    assert cache_key("windows", "3.13", LOCK) != base, "Another OS must give another key."
    assert cache_key("linux", "3.12", LOCK) != base, "Another Python version must give another key."
    assert cache_key("windows", "3.12", LOCK) == "uv-windows-3.12-" + digest12(LOCK), "The digest part depends only on the lock text."


def test_digest_is_twelve_lowercase_hex_characters():
    got = cache_key("macos", "3.11", LOCK)
    assert re.fullmatch(r"uv-macos-3\.11-[0-9a-f]{12}", got), f"Got {got!r}. The digest is exactly 12 lower-case hexadecimal characters (use hexdigest()[:12])."


def test_empty_lock_text():
    got = cache_key("linux", "3.13", "")
    assert got == "uv-linux-3.13-e3b0c44298fc", f"Got {got!r}. The sha256 of the empty text starts with e3b0c44298fc."


def test_text_is_encoded_as_utf8():
    text = 'name = "café"\n'
    got = cache_key("linux", "3.13", text)
    assert got == "uv-linux-3.13-" + digest12(text), f"Got {got!r}. Encode the lock text as UTF-8 before hashing (non-ASCII characters are two bytes)."
