import pytest

from solution import checked_add, int_range, wrapping_add


@pytest.mark.parametrize("name,expected", [
    ("u8", (0, 255)),
    ("i8", (-128, 127)),
    ("u16", (0, 65535)),
    ("i16", (-32768, 32767)),
    ("u32", (0, 4294967295)),
    ("i32", (-2147483648, 2147483647)),
    ("u64", (0, 18446744073709551615)),
    ("i64", (-9223372036854775808, 9223372036854775807)),
])
def test_int_range(name, expected):
    assert int_range(name) == expected, (
        f"{name}: expected {expected}. Unsigned is 0..2**n-1; signed is -2**(n-1)..2**(n-1)-1.")


@pytest.mark.parametrize("name", ["usize", "f32", "int", "i128", "", "U8"])
def test_unknown_type_raises(name):
    with pytest.raises(ValueError):
        int_range(name)


def test_wrapping_chapter_example():
    assert wrapping_add(250, 10, "u8") == 4, "250 + 10 = 260, and 260 - 256 = 4 in a u8."
    assert wrapping_add(200, 100, "u8") == 44, "200 + 100 = 300, and 300 - 256 = 44."


def test_wrapping_in_range_is_unchanged():
    assert wrapping_add(100, 27, "i8") == 127, "A sum that fits must come back unchanged."
    assert wrapping_add(0, 0, "u64") == 0
    assert wrapping_add(-5, 3, "i32") == -2


def test_wrapping_signed_overflow_up():
    assert wrapping_add(127, 1, "i8") == -128, "127 + 1 in an i8 wraps to the minimum, -128."
    assert wrapping_add(2147483647, 1, "i32") == -2147483648, "i32 maximum plus one wraps to the i32 minimum."
    assert wrapping_add(100, 100, "i8") == -56, "100 + 100 = 200, and 200 - 256 = -56 in an i8."


def test_wrapping_signed_overflow_down():
    assert wrapping_add(-128, -1, "i8") == 127, "-128 + -1 wraps around to 127."
    assert wrapping_add(-100, -100, "i8") == 56, "-200 + 256 = 56 in an i8."


def test_wrapping_u64_edges():
    assert wrapping_add(18446744073709551615, 1, "u64") == 0, "u64 maximum plus one wraps to 0."
    assert wrapping_add(18446744073709551615, 18446744073709551615, "u64") == 18446744073709551614


def test_wrapping_result_is_always_in_range():
    for name in ("i8", "u8", "i16", "u16"):
        lo, hi = int_range(name)
        for a in (lo, lo + 1, 0 if lo <= 0 <= hi else lo, hi - 1, hi):
            for b in (lo, 1 if hi >= 1 else hi, hi):
                got = wrapping_add(a, b, name)
                assert lo <= got <= hi, f"wrapping_add({a}, {b}, {name!r}) = {got} is outside {lo}..{hi}."
                assert (got - (a + b)) % (hi - lo + 1) == 0, (
                    f"wrapping_add({a}, {b}, {name!r}) = {got} differs from the true sum by a non-multiple of the size.")


def test_checked_fits():
    assert checked_add(250, 5, "u8") == 255, "250 + 5 = 255 is the largest u8: it fits."
    assert checked_add(-100, 100, "i8") == 0, "A sum of 0 fits; return 0, not None."
    assert checked_add(1, 2, "i64") == 3


def test_checked_overflow_is_none():
    assert checked_add(250, 10, "u8") is None, "250 + 10 = 260 does not fit in a u8: return None."
    assert checked_add(127, 1, "i8") is None, "127 + 1 does not fit in an i8."
    assert checked_add(-128, -1, "i8") is None, "-129 is below the i8 minimum: return None too."
    assert checked_add(18446744073709551615, 1, "u64") is None, "u64 maximum plus one does not fit."


def test_checked_zero_is_not_none():
    assert checked_add(0, 0, "u8") == 0, "0 is a valid result. Test 'is None', not 'if not result'."
