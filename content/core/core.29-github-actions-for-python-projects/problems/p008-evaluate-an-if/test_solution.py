import pytest

from solution import should_run

CTX = {"github": {"ref": "refs/heads/main", "event_name": "push", "event": {"number": "7"},
                  "empty": "", "no": False, "yes": True}}
MAIN = "refs/heads/main"


def test_chapter_table():
    cases = [("github.ref == 'refs/heads/main'", "success", True),
             ("github.ref == 'refs/heads/main' && success()", "failure", False),
             ("failure() || github.event_name == 'push'", "success", True),
             ("always()", "failure", True),
             ("!cancelled()", "failure", True),
             ("!(github.event_name == 'push') || failure()", "success", False)]
    for expr, status, want in cases:
        got = should_run(expr, CTX, status)
        assert got is want, f"should_run({expr!r}, status={status!r}) gave {got}, expected {want}. Re-read the precedence and the status functions."


def test_status_functions_truth_table():
    # success() is true only for 'success', failure() only for 'failure', cancelled() only for 'cancelled', always() for all.
    table = {"success": (True, False, False, True), "failure": (False, True, False, True),
             "cancelled": (False, False, True, True)}
    for status, (s, f, c, a) in table.items():
        assert should_run("success()", CTX, status) is s, f"success() with status {status!r} should be {s}."
        assert should_run("failure()", CTX, status) is f, f"failure() with status {status!r} should be {f}."
        assert should_run("cancelled()", CTX, status) is c, f"cancelled() with status {status!r} should be {c}."
        assert should_run("always()", CTX, status) is a, "always() is true whatever the status."


def test_default_status_is_success():
    assert should_run("success()", CTX) is True, "The default status is 'success'."
    assert should_run("failure()", CTX) is False, "With the default status, failure() is false."


def test_result_is_a_real_bool():
    assert should_run("github.ref", CTX) is True, "A non-empty text is true: return bool(result), not the text."
    assert should_run("github.empty", CTX) is False, "An empty text is false."
    assert should_run("'abc'", CTX) is True and should_run("''", CTX) is False, "A quoted string alone follows the same rule."


def test_comparisons():
    assert should_run("github.event_name != 'push'", CTX) is False, "!= is the opposite of ==."
    assert should_run("github.event.number == '7'", CTX) is True, "A dotted name may be deeper than two levels."
    assert should_run("'a b' == 'a b'", CTX) is True, "A string may contain spaces."
    assert should_run("'a && b' == 'a && b'", CTX) is True, "Operator characters inside quotes are part of the string."
    assert should_run("github.event_name=='push'", CTX) is True, "Spaces around operators are optional."
    assert should_run("github.ref == 'Refs/Heads/Main'", CTX) is False, "In this model the comparison is case-sensitive."


def test_and_binds_tighter_than_or():
    # Hand trace: A = (event == 'push') True, B = (ref == 'x') False, C = (event == 'pr') False.
    # A || B && C = A || (B && C) = True || False = True.   The wrong reading (A || B) && C = True && False = False.
    expr = "github.event_name == 'push' || github.ref == 'x' && github.event_name == 'pr'"
    assert should_run(expr, CTX) is True, "&& binds tighter than ||: A || B && C is A || (B && C), here True."
    # B && C || A = (B && C) || A = False || True = True as well; and B || C && A = False || (False && True) = False.
    assert should_run("github.ref == 'x' || github.event_name == 'pr' && github.event_name == 'push'", CTX) is False, \
        "B || C && A is B || (C && A) = False || False = False. If you got True, you grouped (B || C) first."


def test_parentheses_override_precedence():
    # Hand trace: (A || B) && C with A True, B False, C False -> True && False = False.
    expr = "(github.event_name == 'push' || github.ref == 'x') && github.event_name == 'pr'"
    assert should_run(expr, CTX) is False, "Parentheses first: (True || False) && False is False."
    assert should_run("((success()))", CTX) is True, "Parentheses may be nested."
    assert should_run("!(success() && failure())", CTX) is True, "! applies to the whole parenthesised group."


def test_not_is_the_tightest_operator():
    # Hand trace: empty = '' (false), no = False. (!empty) == no -> True == False -> False.
    # A parser that reads !(empty == no) would get !( '' == False ) = !False = True.
    assert should_run("!github.empty == github.no", CTX) is False, "! binds tighter than ==: (!github.empty) == github.no is True == False, so False."
    assert should_run("!!success()", CTX) is True, "Two ! cancel out."
    assert should_run("!failure() && !cancelled()", CTX) is True, "! applies to the next operand only, then && joins."


def test_typical_conditions():
    # push to main, previous steps ok -> deploy; same on a failed run -> no deploy; on a failed run -> notify.
    deploy = "github.ref == 'refs/heads/main' && github.event_name == 'push' && success()"
    assert should_run(deploy, CTX, "success") is True, "A push to main with success() should deploy."
    assert should_run(deploy, CTX, "failure") is False, "After a failure, success() is false so the deploy condition is false."
    other = {"github": {"ref": "refs/heads/dev", "event_name": "push"}}
    assert should_run(deploy, other, "success") is False, "On another branch the condition is false."
    assert should_run("failure() || cancelled()", other, "cancelled") is True, "A cancelled run matches cancelled()."


@pytest.mark.parametrize("expr", [
    "", "   ", "github.ref = 'x'", "'abc", "(success()", "success())", "success() &&", "&& success()", "|| always()",
    "!", "success() success()", "github.ref ==", "== 'x'", "foo()", "success(", "success(1)", "github.nope == 'x'",
    "github.ref.more == 'x'", "unknown", "a # b", "success() & failure()", "github.ref == == 'x'", "( )",
])
def test_bad_expressions_raise_value_error(expr):
    with pytest.raises(ValueError):
        should_run(expr, CTX)
