import copy

from solution import three_way_merge

OPEN, MID, CLOSE = "<<<<<<< ours", "=======", ">>>>>>> theirs"


def merge(base, ours, theirs):
    """Space-separated words as lines, to keep the cases short."""
    return three_way_merge(base.split(), ours.split(), theirs.split())


def test_returns_a_tuple_of_lines_and_count():
    got = merge("a b", "a b", "a b")
    assert isinstance(got, tuple) and len(got) == 2, f"Got {got!r}. Return a tuple (merged_lines, conflict_count)."
    assert got == (["a", "b"], 0), f"Got {got!r}. Nobody changed anything: the base, no conflict."


def test_only_one_side_changed():
    assert merge("a b c", "a B c", "a b c") == (["a", "B", "c"], 0), "Only ours changed b: take our line."
    assert merge("a b c", "a b c", "a b C") == (["a", "b", "C"], 0), "Only theirs changed c: take their line."
    assert merge("a b c", "a b c", "a b c x") == (["a", "b", "c", "x"], 0), "Only theirs appended x: keep it."


def test_item_txt_from_the_chapter():
    # Section 4.1: base / ours (main) / theirs (sale).
    base = ["title: Shop", "price: 10", "colour: red", "size: M"]
    ours = ["title: Corner Shop", "price: 12", "colour: red", "size: M"]
    theirs = ["title: Shop", "price: 8", "colour: red", "size: L"]
    merged, count = three_way_merge(base, ours, theirs)
    expected = [OPEN, "title: Corner Shop", "price: 12", MID, "title: Shop", "price: 8", CLOSE,
                "colour: red", "size: L"]
    assert merged == expected, (
        f"Got {merged}. Our edit covers title AND price (one region), theirs covers price: they overlap, so both "
        "lines are inside one conflict. size: L is separated by the untouched colour line and goes through.")
    assert count == 1, f"Got {count} conflicts. One cluster conflicts."


def test_git_merge_file_cases():
    # Section 4.5, base "a b c d e".
    got = merge("a b c d e", "a B c d e", "a b c d E")
    assert got == (["a", "B", "c", "d", "E"], 0), f"Got {got}. b and e are far apart: both changes go in, clean."
    got = merge("a b c d e", "a b X d e", "a b Y d e")
    assert got == (["a", "b", OPEN, "X", MID, "Y", CLOSE, "d", "e"], 1), (
        f"Got {got}. Both changed c, differently: one conflict with markers '<<<<<<< ours', '=======', '>>>>>>> theirs'.")
    got = merge("a b c d e", "a b X d e", "a b X d e")
    assert got == (["a", "b", "X", "d", "e"], 0), f"Got {got}. The SAME change on both sides is not a conflict."


def test_neighbouring_lines_conflict():
    # Table of section 4.5, row 1: the two edits touch.
    got = merge("a b c d", "A b c d", "a B c d")
    assert got == ([OPEN, "A", "b", MID, "a", "B", CLOSE, "c", "d"], 1), (
        f"Got {got}. Edits on neighbouring lines TOUCH (their start <= our end), so they form one conflict. "
        "Did you group with < instead of <=?")


def test_one_untouched_line_between_is_clean():
    # Table row 2.
    got = merge("a b c d", "A b c d", "a b C d")
    assert got == (["A", "b", "C", "d"], 0), f"Got {got}. Line b is untouched between the edits: two clusters, clean."


def test_both_append_different_lines():
    # Table row 3.
    got = merge("a b c d", "a b c d x", "a b c d y")
    assert got == (["a", "b", "c", "d", OPEN, "x", MID, "y", CLOSE], 1), (
        f"Got {got}. Both inserted at the end (the same place): a conflict.")


def test_delete_next_to_a_change():
    # Table row 4: ours deletes b, theirs changes c.
    got = merge("a b c d", "a c d", "a b C d")
    assert got == (["a", OPEN, "c", MID, "b", "C", CLOSE, "d"], 1), (
        f"Got {got}. Our deletion of b (region b) touches their change of c: one cluster covering b and c. Our text "
        "for it is ['c'], theirs is ['b', 'C'].")


def test_delete_far_from_a_change():
    # The chapter's "predict the output": ours deletes c, theirs changes e.
    got = merge("a b c d e", "a b d e", "a b c d E")
    assert got == (["a", "b", "d", "E"], 0), f"Got {got}. d is untouched between the edits: clean, a b d E."


def test_two_separate_conflicts_are_counted():
    got = merge("a b c d e", "X b c d Y", "Z b c d W")
    expected = [OPEN, "X", MID, "Z", CLOSE, "b", "c", "d", OPEN, "Y", MID, "W", CLOSE]
    assert got == (expected, 2), f"Got {got}. Two clusters, both conflicting: count 2, and the untouched b c d between them."


def test_empty_base():
    assert merge("", "x", "y") == ([OPEN, "x", MID, "y", CLOSE], 1), "Both sides created different content: a conflict."
    assert merge("", "x", "x") == (["x"], 0), "Both sides created the same content: no conflict."


def test_inputs_are_not_changed():
    base, ours, theirs = ["a", "b", "c"], ["a", "B", "c"], ["a", "b", "C"]
    before = copy.deepcopy((base, ours, theirs))
    three_way_merge(base, ours, theirs)
    assert (base, ours, theirs) == before, "three_way_merge changed its inputs. Build new lists instead."
