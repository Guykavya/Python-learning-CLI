import pytest

from solution import parse_conflicts, resolve

# The file of chapter section 4.1, exactly as git wrote it.
ITEM = ("<<<<<<< HEAD\n"
        "title: Corner Shop\n"
        "price: 12\n"
        "=======\n"
        "title: Shop\n"
        "price: 8\n"
        ">>>>>>> sale\n"
        "colour: red\n"
        "size: L\n")

# The same conflict in diff3 style (section 4.3).
ITEM_DIFF3 = ("<<<<<<< HEAD\n"
              "title: Corner Shop\n"
              "price: 12\n"
              "||||||| b66858b\n"
              "title: Shop\n"
              "price: 10\n"
              "=======\n"
              "title: Shop\n"
              "price: 8\n"
              ">>>>>>> sale\n"
              "colour: red\n"
              "size: L\n")

def expect_value_error(call, why):
    try:
        call()
    except ValueError:
        return
    pytest.fail(f"No ValueError was raised. {why}")


TWO = "a\n<<<<<<< ours\nX\n=======\nY\n>>>>>>> theirs\nb\n<<<<<<< ours\nP\n=======\n>>>>>>> theirs\nc"


def test_parse_the_chapter_file():
    got = parse_conflicts(ITEM)
    expected = [(["title: Corner Shop", "price: 12"], ["title: Shop", "price: 8"])]
    assert got == expected, (f"Got {got}. One block: our two lines, then their two lines. The marker lines carry "
                             "labels (HEAD, sale): match them with startswith, not ==.")


def test_parse_diff3_leaves_out_the_base():
    got = parse_conflicts(ITEM_DIFF3)
    expected = [(["title: Corner Shop", "price: 12"], ["title: Shop", "price: 8"])]
    assert got == expected, (f"Got {got}. The lines after '|||||||' up to '=======' are the BASE: they belong to "
                             "neither side.")


def test_parse_two_blocks_and_an_empty_side():
    got = parse_conflicts(TWO)
    assert got == [(["X"], ["Y"]), (["P"], [])], (
        f"Got {got}. Two blocks in order; in the second, their side is empty (they deleted the line).")


def test_parse_no_conflicts():
    got = parse_conflicts("just\ntext\n")
    assert got == [], f"Got {got}. No markers, no blocks."


def test_resolve_ours_and_theirs():
    got = resolve(ITEM, "ours")
    assert got == "title: Corner Shop\nprice: 12\ncolour: red\nsize: L\n", (
        f"Got {got!r}. Keep our lines in place of the block; the lines after it stay.")
    got = resolve(ITEM, "theirs")
    assert got == "title: Shop\nprice: 8\ncolour: red\nsize: L\n", f"Got {got!r}. Keep their lines in place of the block."


def test_resolve_both_is_ours_then_theirs():
    got = resolve(TWO, "both")
    assert got == "a\nX\nY\nb\nP\nc", (f"Got {got!r}. 'both' writes our lines, then theirs, for every block. The input "
                                       "has no final newline, so neither has the result.")


def test_resolve_keeps_the_final_newline_rule():
    assert resolve("a\n<<<<<<< x\nX\n=======\nY\n>>>>>>> y\nb\n", "ours") == "a\nX\nb\n", (
        "The input ends with a newline, so the result does too.")
    assert resolve("a\n<<<<<<< x\nX\n=======\nY\n>>>>>>> y\nb", "ours") == "a\nX\nb", (
        "The input has no final newline: do not add one.")


def test_resolve_diff3_drops_the_base():
    got = resolve(ITEM_DIFF3, "both")
    assert got == "title: Corner Shop\nprice: 12\ntitle: Shop\nprice: 8\ncolour: red\nsize: L\n", (
        f"Got {got!r}. 'both' is ours then theirs; the base lines (price: 10) are not part of either.")


def test_text_without_conflicts_is_unchanged():
    assert resolve("x\ny\n", "theirs") == "x\ny\n", "Without blocks, resolve returns the same text."


def test_unclosed_block_raises():
    expect_value_error(lambda: parse_conflicts("a\n<<<<<<< HEAD\nX\n=======\nY\n"),
                       "The text ends inside a block (no '>>>>>>>' line): raise ValueError, do not return half a block.")
    expect_value_error(lambda: resolve("a\n<<<<<<< HEAD\nX\n", "ours"),
                       "This block has no '=======' and no '>>>>>>>': resolve must raise ValueError too.")


def test_unknown_side_raises():
    expect_value_error(lambda: resolve(ITEM, "mine"),
                       "side must be 'ours', 'theirs' or 'both'; check it before resolving and raise ValueError.")
