from solution import check_borrows


def test_empty():
    assert check_borrows([]) == [], "No statements, no violations: return an empty list."


def test_many_readers_are_fine():
    prog = [("borrow", "r1", "a"), ("borrow", "r2", "a"), ("borrow", "r3", "a")]
    assert check_borrows(prog) == [], "Any number of shared borrows may be alive together."


def test_one_writer_is_fine():
    assert check_borrows([("borrow_mut", "w", "a")]) == [], "A single mutable borrow is allowed."


def test_reader_then_writer():
    prog = [("borrow", "r", "a"), ("borrow_mut", "w", "a")]
    assert check_borrows(prog) == [2], "Statement 2 asks for a writer while a reader is alive."


def test_writer_then_reader():
    prog = [("borrow_mut", "w", "a"), ("borrow", "r", "a")]
    assert check_borrows(prog) == [2], "Statement 2 asks for a reader while a writer is alive."


def test_two_writers():
    prog = [("borrow_mut", "w", "a"), ("borrow_mut", "w2", "a")]
    assert check_borrows(prog) == [2], "Two mutable borrows of the same value may not be alive together."


def test_readers_then_writer_after_all_ended():
    prog = [("borrow", "r1", "a"), ("borrow", "r2", "a"), ("end", "r1"), ("end", "r2"), ("borrow_mut", "w", "a")]
    assert check_borrows(prog) == [], "After both readers ended nobody else is alive: the writer is fine."


def test_writer_blocked_while_one_reader_is_still_alive():
    prog = [("borrow", "r1", "a"), ("borrow", "r2", "a"), ("end", "r1"), ("borrow_mut", "w", "a")]
    assert check_borrows(prog) == [4], "r2 is still alive at statement 4, so the writer is refused."


def test_end_of_the_writer_allows_readers():
    prog = [("borrow_mut", "w", "a"), ("end", "w"), ("borrow", "r", "a"), ("borrow", "r2", "a")]
    assert check_borrows(prog) == [], "After end w the value has no writer: readers are fine."


def test_different_values_are_independent():
    prog = [("borrow_mut", "w", "a"), ("borrow", "r", "b"), ("borrow_mut", "v", "b")]
    assert check_borrows(prog) == [3], (
        "Statement 2 borrows b, not a, so it is fine. Statement 3 wants a writer of b while r (a reader of b) is alive.")
    assert check_borrows([("borrow_mut", "w", "a"), ("borrow", "r", "b")]) == [], (
        "A writer of a does not block a reader of b.")


def test_a_failed_request_has_no_effect():
    prog = [("borrow_mut", "w", "a"), ("borrow", "r", "a"), ("end", "w"), ("borrow", "r", "a")]
    assert check_borrows(prog) == [2], (
        "Statement 2 fails and r is NOT created. After end w, statement 4 is fine.")


def test_a_failed_writer_does_not_block_later_requests():
    prog = [("borrow", "r", "a"), ("borrow_mut", "w", "a"), ("borrow_mut", "w2", "a"), ("end", "r"), ("borrow_mut", "w3", "a")]
    assert check_borrows(prog) == [2, 3], (
        "Statements 2 and 3 fail because r is alive. They create nothing, so after end r the writer w3 is accepted.")


def test_end_of_unknown_or_ended_borrows_is_ignored():
    prog = [("end", "zz"), ("borrow_mut", "w", "a"), ("end", "w"), ("end", "w"), ("borrow_mut", "w2", "a")]
    assert check_borrows(prog) == [], "end of an unknown or already ended name does nothing and must not crash."


def test_several_violations_in_one_program():
    prog = [
        ("borrow", "r1", "a"), ("borrow", "r2", "a"), ("borrow", "r3", "a"),
        ("borrow_mut", "w", "a"),
        ("end", "r1"), ("end", "r2"),
        ("borrow_mut", "w", "a"),
        ("end", "r3"),
        ("borrow_mut", "w", "a"),
        ("borrow", "r4", "a"),
    ]
    assert check_borrows(prog) == [4, 7, 10], (
        "Statement 4: three readers alive. Statement 7: r3 still alive. Statement 9 works (nobody alive). "
        "Statement 10: the writer from statement 9 is alive.")


def test_a_name_can_be_reused_after_it_ended():
    prog = [("borrow_mut", "w", "a"), ("end", "w"), ("borrow", "w", "a"), ("borrow_mut", "x", "a")]
    assert check_borrows(prog) == [4], "The second w is a shared borrow and is alive at statement 4."
