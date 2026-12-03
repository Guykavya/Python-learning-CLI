from solution import check_moves


def test_empty_program_is_fine():
    assert check_moves([]) is None, "No statements, no mistakes: return None."


def test_simple_use_is_fine():
    assert check_moves([("let", "a"), ("use", "a")]) is None, "a is created and then used: fine."


def test_use_after_move():
    prog = [("let", "a"), ("move", "a", "b"), ("use", "a")]
    assert check_moves(prog) == 3, "Statement 3 uses a, which statement 2 moved into b. Indexes start at 1."


def test_the_new_owner_is_valid():
    prog = [("let", "a"), ("move", "a", "b"), ("use", "b")]
    assert check_moves(prog) is None, "After move a b the name b owns the value, so using b is fine."


def test_moving_a_moved_value_again():
    prog = [("let", "a"), ("move", "a", "b"), ("move", "a", "c")]
    assert check_moves(prog) == 3, "a was already moved: moving it a second time is a use after move (statement 3)."


def test_chain_of_moves():
    prog = [("let", "a"), ("move", "a", "b"), ("use", "b"), ("move", "b", "c"), ("use", "b")]
    assert check_moves(prog) == 5, "b was moved into c in statement 4, so the use of b in statement 5 is the error."


def test_clone_keeps_the_source_valid():
    prog = [("let", "a"), ("clone", "a", "b"), ("use", "a"), ("use", "b"), ("move", "a", "c"), ("use", "b")]
    assert check_moves(prog) is None, (
        "A clone copies: a and b are both valid. Moving a later does not affect b, so nothing is wrong.")


def test_clone_of_a_moved_value():
    prog = [("let", "a"), ("clone", "a", "b"), ("move", "a", "c"), ("clone", "a", "d")]
    assert check_moves(prog) == 4, "Cloning a needs a to be valid, but statement 3 moved it."


def test_move_of_a_moved_value_does_not_create_destination():
    prog = [("let", "a"), ("move", "a", "b"), ("move", "a", "c"), ("use", "c")]
    assert check_moves(prog) == 3, "Report the first problem (statement 3), not the later use of c."


def test_unknown_name_counts_as_invalid():
    assert check_moves([("use", "x")]) == 1, "x was never created: using it is an error at statement 1."
    assert check_moves([("let", "a"), ("use", "b")]) == 2, "b was never created: error at statement 2."
    assert check_moves([("let", "a"), ("move", "q", "b")]) == 2, "The source of a move must exist too."


def test_only_the_first_problem_is_reported():
    prog = [("let", "a"), ("move", "a", "b"), ("use", "a"), ("use", "a")]
    assert check_moves(prog) == 3, "Return the index of the first problem (3), not the last (4)."


def test_a_name_can_be_created_again():
    prog = [("let", "a"), ("move", "a", "b"), ("let", "a"), ("use", "a")]
    assert check_moves(prog) is None, "let a creates a new owner for the name a: it is valid again."


def test_move_back_into_the_old_name():
    prog = [("let", "a"), ("move", "a", "b"), ("move", "b", "c"), ("move", "c", "a"), ("use", "a")]
    assert check_moves(prog) is None, "The value travelled a -> b -> c -> a. The final owner is a, so use a is fine."
    assert check_moves(prog + [("use", "b")]) == 6, "b gave the value away in statement 3, so using it in 6 is an error."


def test_move_to_an_existing_name_replaces_it():
    prog = [("let", "a"), ("let", "b"), ("move", "b", "c"), ("move", "a", "b"), ("use", "b")]
    assert check_moves(prog) is None, "b was moved away, then became the destination of move a b: valid again."


def test_move_onto_itself():
    prog = [("let", "a"), ("move", "a", "a"), ("use", "a")]
    assert check_moves(prog) is None, "Remove the source first, then add the destination: a is valid afterwards."
