import hashlib
import json
import re

import pytest
from solution import cache_key, normalise_question

Q = "How long do I have to return an unused item?"
BASE = dict(scope="public", model_id="kestrel-chat@2025-01-15", prompt_version="p1", index_version="idx-1")


def test_normalise_the_example_of_the_chapter():
    assert normalise_question("  How LONG do I have to return an unused item??  ") == "how long do i have to return an unused item", (
        "lower-case, drop the punctuation, collapse every run of spaces into one.")


@pytest.mark.parametrize("raw, expected", [
    ("Does the Aurora 3 weigh 2.9 kg?", "does the aurora 3 weigh 2.9 kg"),
    ("Orders over $75 ship FREE", "orders over $75 ship free"),
    ("Can I return my sleeping-bag?", "can i return my sleeping-bag"),
    ("what\tis\nthe  warranty,   exactly?!", "what is the warranty exactly"),
    ("don't panic", "don t panic"),
    ("", ""),
    ("???", ""),
])
def test_normalise_keeps_digits_dollars_dots_and_hyphens(raw, expected):
    assert normalise_question(raw) == expected, (
        f"{raw!r} should become {expected!r}: words are runs of a-z, 0-9, $, . and -, everything else only separates words (so an apostrophe splits the word).")


def test_the_key_is_a_sha256_hex_digest_of_the_json_list():
    parts = ["public", "kestrel-chat@2025-01-15", "p1", "idx-1", "how long do i have to return an unused item"]
    expected = hashlib.sha256(json.dumps(parts).encode("utf-8")).hexdigest()
    assert cache_key(Q, **BASE) == expected, "the key is sha256(json.dumps([scope, model_id, prompt_version, index_version, normalised_question]).encode('utf-8')).hexdigest()."
    assert re.fullmatch(r"[0-9a-f]{64}", cache_key(Q, **BASE)), "a lower-case hex digest of 64 characters."


def test_the_key_is_stable_between_calls():
    assert cache_key(Q, **BASE) == cache_key(Q, **BASE), "the same input must always give the same key (do not use hash(), it changes between runs)."


@pytest.mark.parametrize("variant", ["how long do i have to return an unused item", "HOW LONG DO I HAVE TO RETURN AN UNUSED ITEM???",
                                     "  How long   do I have to\treturn an unused item ?", "How long do I have to return an unused item!?"])
def test_spelling_variants_of_one_question_share_a_key(variant):
    assert cache_key(variant, **BASE) == cache_key(Q, **BASE), f"{variant!r} is the same question as {Q!r} once case, spaces and punctuation are normalised: it must hit the same cache entry."


def test_a_different_question_has_a_different_key():
    assert cache_key("How long is the warranty on tents?", **BASE) != cache_key(Q, **BASE), "different words, different key."


@pytest.mark.parametrize("field, other", [("scope", "user:ana"), ("model_id", "kestrel-chat@2025-04-02"), ("prompt_version", "p2"), ("index_version", "idx-2")])
def test_changing_any_part_changes_the_key(field, other):
    changed = cache_key(Q, **{**BASE, field: other})
    assert changed != cache_key(Q, **BASE), (f"changing {field} must change the key: otherwise the cache serves an answer produced under the OLD {field} "
                                             "(another user's answer, an old model's answer, an answer from old documents).")


def test_parts_cannot_slide_into_each_other():
    a = cache_key(Q, scope="a|b", model_id="c", prompt_version="p1", index_version="idx-1")
    b = cache_key(Q, scope="a", model_id="b|c", prompt_version="p1", index_version="idx-1")
    assert a != b, "a plain '|'.join makes these two different situations one key. Quote the parts (json.dumps of a list) so that the boundaries survive."
    c = cache_key("x", scope="s", model_id="m", prompt_version="p", index_version="1 2")
    d = cache_key("2 x", scope="s", model_id="m", prompt_version="p", index_version="1")
    assert c != d, "the index version and the start of the question must not merge."


def test_the_key_has_a_fixed_size():
    assert len(cache_key("x " * 5000, **BASE)) == 64, "a long question still gives a 64-character key (that is what the hash is for)."
