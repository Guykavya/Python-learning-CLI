import re

import pytest

from solution import truncate

MARKER = re.compile(r"\n\[\.\.\. (\d+) characters omitted \.\.\.\]\n")


def parts(out):
    m = MARKER.search(out)
    assert m, f"a shortened result must contain the marker line '[... N characters omitted ...]' between newlines (got {out[:80]!r}...)."
    return out[: m.start()], int(m.group(1)), out[m.end():]


def test_short_text_is_unchanged():
    assert truncate("hello", 100) == "hello", "text within the limit is returned as it is."
    assert truncate("x" * 100, 100) == "x" * 100, "exactly `limit` characters is still within the limit."
    assert truncate("", 10) == "", "An empty text is within every limit: return it unchanged."


def test_keeps_both_ends():
    text = "A" * 1500 + "-----MIDDLE-----" * 100 + "Z" * 1500
    out = truncate(text, 2000)
    assert out.startswith("A" * 900), "keep the beginning: headers, first lines, the start of a listing."
    assert out.endswith("Z" * 900), "keep the end too: error messages and totals are often at the end."
    assert "MIDDLE" not in out, "the middle is what is cut."


@pytest.mark.parametrize("n,limit", [(4600, 2000), (2001, 2000), (10_000, 500), (1_000_000, 2000), (150, 100), (1234, 1000)])
def test_never_longer_than_the_limit_and_the_count_is_exact(n, limit):
    text = "".join(chr(ord("a") + i % 26) for i in range(n))
    out = truncate(text, limit)
    assert len(out) <= limit, f"the WHOLE result, marker included, must fit in limit={limit} (got {len(out)}). A version that adds the marker on top of `limit` characters overshoots by the marker's length."
    assert len(out) >= limit - 2, "use the budget: the result should be (almost) exactly `limit` characters long."
    head, cut, tail = parts(out)
    assert len(head) + cut + len(tail) == n, f"the number in the marker must be exactly how many characters were removed (head {len(head)} + cut {cut} + tail {len(tail)} != {n})."
    assert text.startswith(head) and text.endswith(tail), "head and tail are the real first and last characters of the text."
    assert abs(len(head) - len(tail)) <= 1, "split the kept characters evenly between the two ends."


def test_marker_length_crosses_a_digit_boundary():
    # cutting 9 vs 10 characters changes the marker's length by one: the count must still be exact
    for n in range(41, 130):          # cut goes from 2 to 3 digits around n = 107
        out = truncate("x" * n, 40)
        assert len(out) <= 40, f"n={n}: result too long ({len(out)})"
        head, cut, tail = parts(out)
        assert len(head) + cut + len(tail) == n, f"n={n}: the marker's number is off; its own length depends on the number of digits."


def test_tiny_limit_falls_back_to_a_plain_cut():
    out = truncate("abcdefghijklmnopqrstuvwxyz" * 3, 10)
    assert out == "abcdefghij", "when the marker itself does not fit with at least one character on each side, just keep the first `limit` characters."
