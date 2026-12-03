import copy

import pytest

from solution import run_todo

COMMITS = {
    "c1": ("Add login form", "+login"),
    "c2": ("WIP", "+typo"),
    "c3": ("Add logout", "+logout"),
    "c4": ("temp debug notes", "+debug"),
}


def run(todo):
    """Run the todo on a copy of COMMITS and give the result as a list of (message, list of changes)."""
    got = run_todo(copy.deepcopy(COMMITS), todo)
    return [(message, list(changes)) for message, changes in got]


def expect_value_error(todo, why):
    try:
        run_todo(copy.deepcopy(COMMITS), todo)
    except ValueError:
        return
    except Exception as error:
        pytest.fail(f"Raised {type(error).__name__}: {error}. Expected ValueError. {why}")
    pytest.fail(f"No ValueError for {todo}. {why}")


def test_chapter_todo():
    # pick c1 -> [Add login form | +login]; squash c2 -> message + "\n\nWIP", +typo;
    # pick c3 -> new commit; drop c4 -> nothing.
    got = run([("pick", "c1"), ("squash", "c2"), ("pick", "c3"), ("drop", "c4")])
    assert got == [("Add login form\n\nWIP", ["+login", "+typo"]), ("Add logout", ["+logout"])], (
        f"Got {got}. squash melts c2 into the commit above it: changes combine (+typo is NOT removed), messages are "
        "joined with a blank line. drop leaves c4 out.")


def test_pick_keeps_the_todo_order():
    got = run([("pick", "c3"), ("pick", "c1")])
    assert got == [("Add logout", ["+logout"]), ("Add login form", ["+login"])], (
        f"Got {got}. The todo is run from top to bottom; reordering lines reorders the commits.")


def test_reword_uses_the_new_message():
    got = run([("reword", "c1", "Add the login form"), ("pick", "c3")])
    assert got == [("Add the login form", ["+login"]), ("Add logout", ["+logout"])], (
        f"Got {got}. reword keeps the change but takes the third item of the tuple as the message.")


def test_fixup_keeps_only_the_previous_message():
    got = run([("pick", "c3"), ("fixup", "c2")])
    assert got == [("Add logout", ["+logout", "+typo"])], (
        f"Got {got}. fixup is squash without the message: 'Add logout' stays alone, but +typo is added.")


def test_squash_chain():
    got = run([("pick", "c1"), ("squash", "c2"), ("squash", "c3")])
    assert got == [("Add login form\n\nWIP\n\nAdd logout", ["+login", "+typo", "+logout"])], (
        f"Got {got}. Two squashes in a row both melt into the same commit, in order.")


def test_reword_then_squash_and_fixup():
    got = run([("reword", "c1", "Login"), ("squash", "c2"), ("fixup", "c4")])
    assert got == [("Login\n\nWIP", ["+login", "+typo", "+debug"])], (
        f"Got {got}. squash appends to the REWORDED message; fixup adds its change but no message.")


def test_drop_everything():
    got = run([("drop", "c1"), ("drop", "c2")])
    assert got == [], f"Got {got}. Every line is a drop: no commits are left."


def test_squash_on_the_first_line_is_an_error():
    expect_value_error([("squash", "c2"), ("pick", "c1")], "The first line has no commit above it to squash into.")
    expect_value_error([("fixup", "c2")], "fixup on the first line has nothing to melt into, like squash.")


def test_squash_after_only_drops_is_an_error():
    expect_value_error([("drop", "c1"), ("squash", "c2")],
                       "drop makes no commit, so the squash still has nothing before it.")


def test_unknown_command_is_an_error():
    expect_value_error([("pick", "c1"), ("edit", "c2")], "'edit' is not one of pick, reword, squash, fixup, drop.")


def test_unknown_commit_is_an_error():
    expect_value_error([("pick", "c9")], "c9 is not in commits: raise ValueError, not KeyError.")


def test_wrong_tuple_length_is_an_error():
    expect_value_error([("reword", "c1")], "reword needs a third item, the new message.")
    expect_value_error([("pick", "c1", "extra")], "pick has exactly two items.")


def test_commits_are_not_changed():
    commits = copy.deepcopy(COMMITS)
    run_todo(commits, [("pick", "c1"), ("squash", "c2"), ("fixup", "c3")])
    assert commits == COMMITS, "run_todo changed the commits dict. Build new lists for the result."
    first = run_todo(commits, [("pick", "c1"), ("squash", "c2")])
    second = run_todo(commits, [("pick", "c1"), ("squash", "c2")])
    assert [tuple(x) for x in first] == [tuple(x) for x in second], "Running the same todo twice must give the same result."
