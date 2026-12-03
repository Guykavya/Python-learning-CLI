import pytest

from solution import check_program


def check(text, expected, why):
    got = check_program(text)
    assert got == expected, f"Got {got!r}, expected {expected!r}. {why}"


# ---------- no errors ----------

def test_empty_and_comment_only_programs():
    check("", [], "An empty text has no statements and no errors.")
    check("\n\n# just a comment\n   \n", [], "Blank lines and comments are skipped.")


def test_the_good_program_of_the_chapter():
    prog = "\nlet a\nborrow r a\nuse r\nend r\nmove a b\nuse b\n"
    check(prog, [], "r ended before a was moved, so every statement is fine.")


def test_shared_borrows_coexist_and_reads_are_allowed():
    prog = "let a\nborrow r1 a\nborrow r2 a\nuse r1\nuse r2\nuse a\nclone a c\nend r1\nend r2\nmove a b\nuse b\nuse c"
    check(prog, [], "Many shared references may be alive; use a and clone a are reads, so they are allowed. "
                    "After both ended, a can move.")


def test_end_releases_a_mutable_borrow():
    prog = "let a\nborrow_mut w a\nend w\nborrow r a\nuse a\nend r\nmove a b"
    check(prog, [], "After end w nobody is alive: a shared borrow, a read and a move are all fine.")


def test_borrows_of_different_values_are_independent():
    prog = "let a\nlet b\nborrow_mut w a\nborrow r b\nuse b\nuse w"
    check(prog, [], "w borrows a and r borrows b: they do not affect each other.")
    check(prog + "\nmove b c", [(7, "move-while-borrowed")], "r (a live reference to b) is still alive at line 7.")


def test_clone_and_move_give_independent_values():
    prog = "let a\nclone a b\nborrow_mut w a\nuse b\nborrow r b\nuse r\nuse w"
    check(prog, [], "b is a separate value: a mutable borrow of a does not affect b.")
    check("let a\nmove a b\nborrow r b\nuse r", [], "b owns the value after the move, so borrowing b is fine.")


# ---------- one test per error code ----------

def test_unknown_name():
    check("use x", [(1, "unknown-name")], "x was never created.")
    check("move q b", [(1, "unknown-name")], "The source of move must exist.")
    check("clone q c", [(1, "unknown-name")], "The source of clone must exist.")
    check("borrow r q", [(1, "unknown-name")], "In borrow r a the name a is the source; r is the new name.")
    check("borrow_mut r q", [(1, "unknown-name")], "Same for borrow_mut.")
    check("end r", [(1, "unknown-name")], "end of a name that was never created.")


def test_redefined():
    check("let a\nlet a", [(2, "redefined")], "a already exists.")
    check("let a\nclone a a", [(2, "redefined")], "clone a a would create a, which exists.")
    check("let a\nborrow a a", [(2, "redefined")], "borrow a a would create a reference called a, which exists.")
    check("let a\nlet b\nmove a b", [(3, "redefined")], "move a b creates b, which exists.")
    check("let a\nmove a b\nlet a", [(3, "redefined")], "A moved name still exists: it may not be created again.")
    check("let a\nborrow r a\nend r\nborrow r a", [(4, "redefined")], "An ended reference still exists as a name.")


def test_wrong_kind():
    check("let a\nborrow r a\nmove r b", [(3, "wrong-kind")], "r is a reference: only values can be moved.")
    check("let a\nborrow r a\nclone r c", [(3, "wrong-kind")], "Only values can be cloned.")
    check("let a\nborrow r a\nborrow r2 r", [(3, "wrong-kind")], "Only values can be borrowed here.")
    check("let a\nborrow r a\nborrow_mut r2 r", [(3, "wrong-kind")], "Only values can be borrowed mutably.")
    check("let a\nend a", [(2, "wrong-kind")], "end needs a reference, not a value.")


def test_use_after_move():
    check("let a\nmove a b\nuse a", [(3, "use-after-move")], "a was moved at line 2.")
    check("let a\nmove a b\nmove a c", [(3, "use-after-move")], "A value cannot be moved twice.")
    check("let a\nmove a b\nclone a c", [(3, "use-after-move")], "A moved value cannot be cloned.")
    check("let a\nmove a b\nborrow r a", [(3, "use-after-move")], "A moved value cannot be borrowed.")
    check("let a\nmove a b\nborrow_mut w a", [(3, "use-after-move")], "A moved value cannot be borrowed mutably.")


def test_move_while_borrowed():
    check("let a\nborrow r a\nmove a b\nuse r", [(3, "move-while-borrowed")],
          "The chapter's example: r is alive when a is moved. The later use r is fine (r is still a live reference).")
    check("let a\nborrow_mut w a\nmove a b", [(3, "move-while-borrowed")], "A live mutable reference blocks a move too.")
    check("let a\nborrow r a\nend r\nmove a b", [], "After end r the move is fine.")


def test_use_while_mut_borrowed():
    check("let a\nborrow_mut w a\nuse a", [(3, "use-while-mut-borrowed")], "While w (mutable) is alive, a may not be read.")
    check("let a\nborrow_mut w a\nclone a c", [(3, "use-while-mut-borrowed")], "A clone reads a: not allowed either.")
    check("let a\nborrow_mut w a\nuse w\nend w\nuse a", [], "Using w is fine; after end w, reading a is fine too.")
    check("let a\nborrow r a\nuse a\nclone a c", [], "A shared reference does not stop reads of a.")


def test_borrow_conflict():
    check("let a\nborrow_mut w a\nborrow r a\nuse w", [(3, "borrow-conflict")],
          "First Try-it of section 12.3: w (mutable) is alive when the shared borrow is requested. use w is fine.")
    check("let a\nborrow r1 a\nborrow r2 a\nborrow_mut w a\nend r1\nend r2\nborrow_mut w2 a", [(4, "borrow-conflict")],
          "Second Try-it of section 12.3: two shared borrows are alive at line 4. Line 7 is fine: w never existed "
          "(no effect) and both readers have ended.")
    check("let a\nborrow_mut w a\nborrow_mut w2 a", [(3, "borrow-conflict")], "Two writers.")
    check("let a\nborrow r a\nborrow_mut w a", [(3, "borrow-conflict")], "A writer while a reader is alive.")


def test_use_after_end():
    check("let a\nborrow r a\nend r\nuse r", [(4, "use-after-end")], "r ended at line 3.")
    check("let a\nborrow r a\nend r\nend r", [(4, "use-after-end")], "A reference cannot end twice.")


def test_bad_statement():
    check("frobnicate a", [(1, "bad-statement")], "Unknown first word.")
    check("let", [(1, "bad-statement")], "let needs one name.")
    check("let a b", [(1, "bad-statement")], "let takes exactly one name.")
    check("let a\nmove a", [(2, "bad-statement")], "move needs two names.")
    check("let a\nuse", [(2, "bad-statement")], "use needs one name.")
    check("let a\nuse a a", [(2, "bad-statement")], "use takes exactly one name.")
    check("let a\nborrow a", [(2, "bad-statement")], "borrow needs two names.")
    check("let a\nborrow r a x", [(2, "bad-statement")], "borrow takes exactly two names.")
    check("end", [(1, "bad-statement")], "end needs one name.")
    check("LET a", [(1, "bad-statement")], "Statement words are lower case; LET is not a word of the language.")


# ---------- order of checks ----------

def test_order_use_after_move_before_redefined():
    check("let a\nlet b\nmove a c\nmove a b", [(4, "use-after-move")],
          "a was moved AND b exists: the first failing check is use-after-move; redefined comes last.")


def test_order_move_while_borrowed_before_redefined():
    check("let a\nlet b\nborrow r a\nmove a b", [(4, "move-while-borrowed")],
          "r is alive AND b exists: move-while-borrowed comes before redefined.")


def test_order_borrow_conflict_before_redefined():
    check("let a\nborrow_mut w a\nlet r\nborrow r a", [(4, "borrow-conflict")],
          "w is alive AND r exists: borrow-conflict comes before redefined.")


def test_order_unknown_name_before_redefined():
    check("let r\nborrow r q", [(2, "unknown-name")], "q is unknown AND r exists: unknown-name comes first.")


def test_order_wrong_kind_before_redefined():
    check("let a\nborrow r a\nborrow r r", [(3, "wrong-kind")], "The source r is a reference AND the new name r exists: wrong-kind first.")


def test_order_move_checks_only_move_while_borrowed():
    check("let a\nborrow_mut w a\nmove a b", [(3, "move-while-borrowed")],
          "move a b is not a read of a: it reports move-while-borrowed, never use-while-mut-borrowed.")


# ---------- no effect on error ----------

def test_failed_move_leaves_the_source_valid():
    check("let a\nlet b\nmove a b\nuse a", [(3, "redefined")],
          "The move failed (b exists), so a was NOT moved and use a is fine.")


def test_failed_borrow_creates_no_reference():
    check("let a\nborrow_mut w a\nborrow r a\nuse r", [(3, "borrow-conflict"), (4, "unknown-name")],
          "The rejected borrow r created nothing, so use r finds no such name.")


def test_failed_end_does_not_change_anything():
    check("let a\nborrow r a\nend r\nend r\nmove a b", [(4, "use-after-end")],
          "The second end fails, r stays ended, and the move is fine (nothing is alive).")


def test_failed_bad_statement_creates_nothing():
    check("let a b\nuse a", [(1, "bad-statement"), (2, "unknown-name")], "A bad statement has no effect: a was never created.")


def test_failed_clone_creates_nothing():
    check("let a\nborrow_mut w a\nclone a c\nend w\nuse c", [(3, "use-while-mut-borrowed"), (5, "unknown-name")],
          "The rejected clone created no c.")


# ---------- line numbers ----------

def test_line_numbers_count_blank_and_comment_lines():
    prog = "# header\n\nlet a\n  # note\nuse b\n\nmove a c\nuse a\n"
    check(prog, [(5, "unknown-name"), (8, "use-after-move")],
          "Line 1 is the comment, line 2 is blank, let a is line 3, use b is line 5, move a c is line 7, use a is line 8.")


def test_extra_spaces_and_indentation():
    prog = "   let   a  \n\tborrow   r    a\n    move  a   b\n"
    check(prog, [(3, "move-while-borrowed")], "Split lines with split(), not split(' '); strip indentation first.")


def test_no_trailing_newline_needed():
    check("let a\nuse b", [(2, "unknown-name")], "The last line counts even without a final newline.")


# ---------- the chapter's programs and a program with every error ----------

def test_chapter_first_version_bad_program():
    prog = "\nlet a\nmove a b\nuse a\nclone a c\nlet b\nborrow r b\nend r\nuse r\nfrobnicate a\nuse nobody\n"
    check(prog, [(4, "use-after-move"), (5, "use-after-move"), (6, "redefined"), (9, "use-after-end"),
                 (10, "bad-statement"), (11, "unknown-name")],
          "This is the table of section 12.2, line by line (line 1 is blank).")


def test_every_error_in_one_program():
    prog = "\n".join([
        "let a",              # 1  ok
        "let b",              # 2  ok
        "borrow_mut w a",     # 3  ok
        "use a",              # 4  use-while-mut-borrowed
        "clone a c",          # 5  use-while-mut-borrowed
        "borrow r a",         # 6  borrow-conflict
        "move a x",           # 7  move-while-borrowed
        "end w",              # 8  ok
        "borrow r a",         # 9  ok (r was never created at line 6)
        "borrow_mut w2 a",    # 10 borrow-conflict (r is alive)
        "end r",              # 11 ok
        "end r",              # 12 use-after-end
        "move a x",           # 13 ok
        "use a",              # 14 use-after-move
        "use x",              # 15 ok
        "let b",              # 16 redefined
        "end b",              # 17 wrong-kind
        "use zzz",            # 18 unknown-name
        "move x",             # 19 bad-statement
    ])
    check(prog, [(4, "use-while-mut-borrowed"), (5, "use-while-mut-borrowed"), (6, "borrow-conflict"),
                 (7, "move-while-borrowed"), (10, "borrow-conflict"), (12, "use-after-end"),
                 (14, "use-after-move"), (16, "redefined"), (17, "wrong-kind"), (18, "unknown-name"),
                 (19, "bad-statement")],
          "Walk it line by line: w is alive on lines 3-7, r is alive on lines 9-10, and nothing is alive from line 11.")


def test_results_are_in_line_order_and_are_tuples():
    got = check_program("use a\nuse b\nuse c")
    assert got == [(1, "unknown-name"), (2, "unknown-name"), (3, "unknown-name")], f"Got {got!r}: one tuple per bad line, in order."
    assert all(isinstance(item, tuple) for item in got), "Each error is a (line_number, code) tuple."
