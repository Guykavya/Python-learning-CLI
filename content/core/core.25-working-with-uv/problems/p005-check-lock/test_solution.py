from solution import check_lock


def test_example_from_the_statement():
    deps = ["requests>=2.31,<3", "six==1.17.0", "rich>=13", "Typing_Extensions"]
    locked = {"requests": "2.34.2", "six": "1.16.0", "typing-extensions": "4.12.2"}
    assert check_lock(deps, locked) == ["rich", "six"], (
        "rich is missing from the lock and six is locked at 1.16.0 but needs ==1.17.0. Return their names, sorted."
    )


def test_everything_ok_gives_empty_list():
    deps = ["requests>=2.31,<3", "six==1.17.0"]
    locked = {"requests": "2.31.0", "six": "1.17.0", "idna": "3.20"}
    assert check_lock(deps, locked) == [], "All specs hold (2.31.0 >= 2.31, 1.17.0 == 1.17.0). Extra locked packages are fine."


def test_no_deps():
    assert check_lock([], {"a": "1"}) == [], "No dependencies means nothing can be wrong."


def test_missing_package():
    assert check_lock(["rich"], {}) == ["rich"], "A bare name still needs to be present in the lock."
    assert check_lock(["rich>=13"], {"six": "1"}) == ["rich"], "A package that is not locked at all is reported."


def test_versions_are_numbers_not_text():
    assert check_lock(["a>=2.9"], {"a": "2.31"}) == [], (
        "2.31 is newer than 2.9. Compare tuples of ints (2, 31) >= (2, 9), not the strings."
    )
    assert check_lock(["a<2.10"], {"a": "2.9.1"}) == [], "2.9.1 is below 2.10 as numbers: (2, 9, 1) < (2, 10)."
    assert check_lock(["a>=2.10"], {"a": "2.9"}) == ["a"], "2.9 is NOT at least 2.10."


def test_upper_bound_is_strict():
    assert check_lock(["a<3"], {"a": "3"}) == ["a"], "'<3' does not allow 3 itself."
    assert check_lock(["a<3"], {"a": "3.0.0"}) == ["a"], "3.0.0 equals 3: trailing zeros do not matter, so '<3' fails."
    assert check_lock(["a<3"], {"a": "2.99.9"}) == [], "2.99.9 is below 3."


def test_lower_bound_is_inclusive():
    assert check_lock(["a>=2.31"], {"a": "2.31"}) == [], "'>=2.31' allows 2.31 itself."
    assert check_lock(["a>=2.31"], {"a": "2.30.9"}) == ["a"], "2.30.9 is below 2.31."


def test_exact_pin_ignores_trailing_zeros():
    assert check_lock(["a==2.0"], {"a": "2.0.0"}) == [], "2.0 and 2.0.0 are the same version."
    assert check_lock(["a==2.0"], {"a": "2.0.1"}) == ["a"], "2.0.1 is not 2.0."


def test_all_conditions_must_hold():
    assert check_lock(["a>=1,<2"], {"a": "2.5"}) == ["a"], "Both conditions are needed: 2.5 breaks '<2'."
    assert check_lock(["a>=1,<2"], {"a": "0.5"}) == ["a"], "0.5 breaks '>=1' even though it passes '<2'."
    assert check_lock(["a>=1,<2"], {"a": "1.5"}) == [], "1.5 is inside the range."


def test_names_are_normalised():
    assert check_lock(["Zope.Interface>=6"], {"zope-interface": "7.0"}) == [], (
        "Zope.Interface normalises to zope-interface, which is the key in the lock."
    )
    assert check_lock(["My_Package==1"], {"my-package": "2"}) == ["my-package"], (
        "The returned name is the NORMALISED name (my-package), not the text of the spec."
    )


def test_result_is_sorted():
    deps = ["zeta", "alpha", "mid==1"]
    assert check_lock(deps, {"mid": "2"}) == ["alpha", "mid", "zeta"], "Return the names sorted alphabetically."


def test_spaces_inside_specs():
    assert check_lock(["a >= 1 , < 2"], {"a": "1.5"}) == [], "Spaces around names, operators and commas must be tolerated: strip each piece."
