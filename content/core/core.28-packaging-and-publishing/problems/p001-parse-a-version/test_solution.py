import pytest

from solution import parse_version

# Expected order (strictly increasing), checked by hand against PEP 440 and the chapter's real packaging output:
#   1.0.dev3 < 1.0a1 < 1.0a2 < 1.0a10 < 1.0b2 < 1.0rc1.dev1 < 1.0rc1 < 1.0 < 1.0.post1.dev1 < 1.0.post1
#   < 1.0.post2 < 1.0.1 < 1.2 < 1.10 < 2
CHAIN = ["1.0.dev3", "1.0a1", "1.0a2", "1.0a10", "1.0b2", "1.0rc1.dev1", "1.0rc1", "1.0",
         "1.0.post1.dev1", "1.0.post1", "1.0.post2", "1.0.1", "1.2", "1.10", "2"]


def test_chapter_sort_order():
    texts = ["1.0.post1", "1.0", "1.0rc1", "1.0b2", "1.0a1", "1.0.dev3", "1.0.0", "1.0.1", "1.10", "1.2"]
    got = sorted(texts, key=parse_version)
    want = ["1.0.dev3", "1.0a1", "1.0b2", "1.0rc1", "1.0", "1.0.0", "1.0.post1", "1.0.1", "1.2", "1.10"]
    assert got == want, f"Got {got}. Order must be dev < a < b < rc < final < post, then the next release."


def test_full_chain_is_strictly_increasing():
    for lower, higher in zip(CHAIN, CHAIN[1:]):
        assert parse_version(lower) < parse_version(higher), (
            f"{lower} must sort BEFORE {higher}. Check the rank of a missing pre/post/dev part.")


def test_numbers_compare_as_numbers():
    assert parse_version("1.10") > parse_version("1.2"), "1.10 is newer than 1.2: convert the release parts with int()."
    assert parse_version("1.0a10") > parse_version("1.0a2"), "The number after a/b/rc is compared as a number too."
    assert parse_version("10.0") > parse_version("9.9.9"), "Compare the release tuple of ints, not text."


def test_trailing_zeros_are_ignored():
    for a, b in [("1.0", "1.0.0"), ("1", "1.0"), ("1.0.0.0", "1"), ("2.10", "2.10.0")]:
        assert parse_version(a) == parse_version(b), f"{a} and {b} are the same version: drop trailing zeros of the release."
    assert parse_version("1.0.1") != parse_version("1.0"), "Only TRAILING zeros are dropped; 1.0.1 is not 1.0."
    assert parse_version("1.0.1") > parse_version("1.0"), "1.0.1 comes after 1.0."
    assert parse_version("1.0.0.1") > parse_version("1.0"), "1.0.0.1 is newer than 1.0 (the middle zeros stay)."
    assert parse_version("1.0.0.1") < parse_version("1.0.1"), "Compare 1.0.0.1 with 1.0.1 as tuples: (1,0,0,1) < (1,0,1)."


def test_spelling_variants_are_equal():
    for a, b in [("1.0-rc.1", "1.0rc1"), ("v1.2", "1.2"), ("1.0RC1", "1.0rc1"), ("01.002", "1.2"),
                 ("  1.2.3  ", "1.2.3"), ("1.0_a_1", "1.0a1"), ("1.0.b.2", "1.0b2")]:
        assert parse_version(a) == parse_version(b), f"{a!r} and {b!r} are the same version: strip, lower-case, allow separators."


def test_dev_only_before_alpha_and_post_after_final():
    assert parse_version("1.0.dev99") < parse_version("1.0a1"), "A dev release of the final sorts before even the first alpha."
    assert parse_version("1.0rc1") < parse_version("1.0"), "A pre-release is older than the release it leads to."
    assert parse_version("1.0.post1") > parse_version("1.0"), "A post-release is newer than the final release."
    assert parse_version("1.0.post1") < parse_version("1.0.1"), "1.0.post1 is still before the next release 1.0.1."
    assert parse_version("1.0.dev1") < parse_version("1.0.dev2"), "Dev numbers compare as numbers."


@pytest.mark.parametrize("text", ["banana", "1.0..1", "", "1.", ".1", "1.0rc", "1.0.post", "1.0.dev", "1.0.dev1.post1",
                                  "1.0.post1.rc1", "2!1.0", "1.0+ubuntu1", "1.0 1", "1.0c1x", "-1.0"])
def test_invalid_versions_raise_value_error(text):
    with pytest.raises(ValueError):
        parse_version(text)
    # (pytest.raises fails with a clear message if nothing is raised or another error type appears)


def test_error_message_contains_the_text():
    with pytest.raises(ValueError) as info:
        parse_version("banana")
    assert "banana" in str(info.value), "Put the bad text in the error message, e.g. f'not a valid version: {text!r}'."
