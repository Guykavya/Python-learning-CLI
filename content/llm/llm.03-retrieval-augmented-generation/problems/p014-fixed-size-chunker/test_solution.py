import pytest

from solution import chunk_fixed

ABC = "abcdefghijklmnopqrstuvwxyz"


def test_the_example():
    assert chunk_fixed(ABC, 10, 3) == ["abcdefghij", "hijklmnopq", "opqrstuvwx", "vwxyz"], "the next chunk starts size - overlap characters later."


@pytest.mark.parametrize("size,overlap", [(10, 0), (10, 3), (7, 6), (5, 2), (26, 5), (40, 10), (1, 0)])
def test_every_character_is_covered_and_sizes_hold(size, overlap):
    chunks = chunk_fixed(ABC, size, overlap)
    assert all(0 < len(c) <= size for c in chunks), "no empty chunk, none longer than size."
    rebuilt = chunks[0] + "".join(c[overlap:] for c in chunks[1:])
    assert rebuilt == ABC, f"size {size}, overlap {overlap}: removing the overlaps must give back the text: {chunks}"


def test_no_extra_chunk_at_an_exact_end():
    assert chunk_fixed(ABC[:20], 10, 0) == ["abcdefghij", "klmnopqrst"], "stop when a chunk reaches the end: no empty third chunk."


def test_overlap_must_be_smaller_than_size():
    for size, overlap in [(5, 5), (5, 9)]:
        with pytest.raises(ValueError):
            chunk_fixed(ABC, size, overlap)


def test_empty_and_whitespace():
    assert chunk_fixed("", 10, 0) == [], "Empty text must give an empty list, not ['']."
    assert chunk_fixed("abcdefghij" + " " * 10, 10, 0) == ["abcdefghij"], "a chunk of only spaces is dropped."
    assert chunk_fixed("  ab  ", 10, 0) == ["ab"], "chunks are stripped."
