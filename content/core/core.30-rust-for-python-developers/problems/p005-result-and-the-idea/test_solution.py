from solution import Err, Ok, run_steps


def positive(n):
    return Ok(n) if n > 0 else Err("not positive")


def double(n):
    return Ok(n * 2)


def add_one(n):
    return Ok(n + 1)


def under_100(n):
    return Ok(n) if n < 100 else Err(f"{n} is too big")


def test_ok_and_err_equality():
    assert Ok(1) == Ok(1), "Two Ok objects with equal values are equal."
    assert Ok(1) != Ok(2), "Ok(1) and Ok(2) differ."
    assert Err("x") == Err("x"), "Two Err objects with equal errors are equal."
    assert Err("x") != Err("y"), "Err('x') and Err('y') differ."


def test_ok_never_equals_err():
    assert Ok(1) != Err(1), "Ok(1) and Err(1) have the same payload but are different variants."
    assert Err(1) != Ok(1), "Err(1) == Ok(1) must be False and must not crash."


def test_is_ok():
    assert Ok(0).is_ok() is True, "Ok(...).is_ok() is True, even for a falsy value like 0."
    assert Err("boom").is_ok() is False, "Err(...).is_ok() is False."


def test_payload_attributes():
    assert Ok(5).value == 5, "Store the success value in .value."
    assert Err("e").error == "e", "Store the error in .error."


def test_all_steps_succeed():
    assert run_steps(5, [double, positive]) == Ok(10), "5 -> double -> 10 -> positive -> Ok(10)."
    assert run_steps(3, [double, add_one, double]) == Ok(14), "3 -> 6 -> 7 -> 14: each step receives the previous value."


def test_empty_steps():
    assert run_steps(7, []) == Ok(7), "No steps: the answer is Ok(start)."


def test_first_error_is_returned():
    assert run_steps(-1, [positive, double]) == Err("not positive"), "positive(-1) fails, so return that Err."


def test_error_in_the_middle():
    assert run_steps(60, [double, under_100, add_one]) == Err("120 is too big"), (
        "60 -> 120, then under_100 fails: the error mentions 120 and add_one must not change it.")


def test_later_steps_do_not_run():
    calls = []

    def spy(n):
        calls.append(n)
        return Ok(n)

    got = run_steps(-1, [positive, spy, spy])
    assert got == Err("not positive"), "The first step fails."
    assert calls == [], "After the first Err the later steps must not run (that is what ? does)."


def test_steps_run_in_order_with_values_passed_along():
    seen = []

    def log(label):
        def step(n):
            seen.append((label, n))
            return Ok(n + 1)
        return step

    assert run_steps(0, [log("a"), log("b"), log("c")]) == Ok(3), "Three +1 steps from 0 give 3."
    assert seen == [("a", 0), ("b", 1), ("c", 2)], "Each step must receive the value inside the previous Ok."


def test_returns_the_err_object_itself():
    boom = Err({"code": 7})
    got = run_steps(1, [lambda n: boom])
    assert got is boom, "Return the very same Err object, not a copy or a bare payload."


def test_original_start_is_not_modified():
    data = [1, 2]
    got = run_steps(data, [lambda d: Ok(d + [3])])
    assert got == Ok([1, 2, 3]) and data == [1, 2], "Steps build new values; the start value stays as it was."
