import pytest

from solution import apply_edits


def test_no_edits():
    assert apply_edits("abc", []) == "abc", "No edits: return the source unchanged."


def test_one_edit():
    assert apply_edits("abcdef", [(1, 3, "X")]) == "aXdef", "Replace source[1:3] ('bc') by 'X'."


def test_two_edits_use_original_offsets():
    got = apply_edits("abcdef", [(1, 3, "X"), (4, 6, "YZ")])
    assert got == "aXdYZ", f"Got {got!r}. Both offsets refer to the ORIGINAL text: 'bc' -> 'X' and 'ef' -> 'YZ'. Apply from the end."


def test_edits_in_any_order():
    got = apply_edits("abcdef", [(4, 6, "YZ"), (1, 3, "X")])
    assert got == "aXdYZ", f"Got {got!r}. The edits may be given in any order; sort them first."


def test_deletion_and_insertion():
    assert apply_edits("hello world", [(5, 11, "")]) == "hello", "text == '' deletes source[5:11]."
    assert apply_edits("helloworld", [(5, 5, " ")]) == "hello world", "start == end inserts the text at that offset."
    assert apply_edits("abc", [(0, 0, ">"), (3, 3, "<")]) == ">abc<", "Insertions at the very start and the very end are allowed."


def test_a_fix_that_changes_the_length_does_not_break_later_offsets():
    source = "import os, sys\nif x == None:\n"
    start_ws = source.index(", sys")
    start_eq = source.index("== None")
    edits = [(start_ws, start_ws + len(", sys"), ""), (start_eq, start_eq + len("== None"), "is None")]
    got = apply_edits(source, edits)
    assert got == "import os\nif x is None:\n", f"Got {got!r}. Removing ', sys' makes the text shorter; the second edit must still hit '== None'."


def test_touching_edits_do_not_overlap():
    got = apply_edits("abcdef", [(0, 3, "X"), (3, 6, "Y")])
    assert got == "XY", f"Got {got!r}. An edit that starts exactly where the previous one ends is fine (use start < previous_end, not <=)."
    got = apply_edits("abcdef", [(2, 4, "X"), (4, 4, "!")])
    assert got == "abX!ef", f"Got {got!r}. An insertion at the end offset of the previous edit is also fine."


def test_overlapping_edits_raise():
    with pytest.raises(ValueError):
        apply_edits("abcdef", [(2, 5, "X"), (4, 6, "Y")])
        pytest.fail("(2, 5) and (4, 6) both want 'e' (offset 4): that is an overlap, raise ValueError.")


def test_insertion_inside_a_replaced_range_overlaps():
    with pytest.raises(ValueError):
        apply_edits("abcdef", [(1, 5, "X"), (3, 3, "!")])
        pytest.fail("An insertion at offset 3 is inside the range (1, 5): overlap, raise ValueError.")


def test_same_insertion_point_keeps_the_given_order():
    got = apply_edits("abc", [(1, 1, "X"), (1, 1, "Y")])
    assert got == "aXYbc", f"Got {got!r}. Two insertions at the same offset are both applied, in the given order."


def test_invalid_ranges_raise():
    for bad in [(-1, 2, "x"), (3, 2, "x"), (0, 99, "x")]:
        with pytest.raises(ValueError):
            apply_edits("abcdef", [bad])
            pytest.fail(f"The edit {bad} is not a valid range of 'abcdef': raise ValueError.")


def test_pure_function_and_nothing_applied_on_error():
    edits = [(4, 6, "YZ"), (1, 3, "X")]
    copy = list(edits)
    apply_edits("abcdef", edits)
    assert edits == copy, "Do not change the edits list (no edits.sort())."
    bad = [(0, 2, "A"), (1, 3, "B")]
    with pytest.raises(ValueError):
        apply_edits("abcdef", bad)
        pytest.fail("(0, 2) and (1, 3) overlap: raise ValueError.")
    assert bad == [(0, 2, "A"), (1, 3, "B")], "The list must be unchanged after an error."
