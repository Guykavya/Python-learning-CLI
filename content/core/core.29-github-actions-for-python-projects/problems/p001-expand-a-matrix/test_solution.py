import copy

from solution import expand_matrix

LINUX, WIN = "ubuntu-latest", "windows-latest"


def test_product_order_first_axis_outermost():
    # Hand trace: os is the first axis, so it changes slowest; python changes fastest.
    # (ubuntu,3.11) (ubuntu,3.12) (windows,3.11) (windows,3.12)
    got = expand_matrix({"os": [LINUX, WIN], "python": ["3.11", "3.12"]})
    want = [{"os": LINUX, "python": "3.11"}, {"os": LINUX, "python": "3.12"},
            {"os": WIN, "python": "3.11"}, {"os": WIN, "python": "3.12"}]
    assert got == want, f"Got {got}. The combinations are the cartesian product; the LAST axis changes fastest (itertools.product order)."


def test_one_axis_and_no_options():
    got = expand_matrix({"python": ["3.11", "3.12", "3.13"]})
    assert got == [{"python": "3.11"}, {"python": "3.12"}, {"python": "3.13"}], f"Got {got}. One axis gives one dict per value."


def test_exclude_all_keys_must_match():
    # Hand trace: 2 x 3 = 6 combos; only (windows, 3.11) matches both keys -> 5 left.
    matrix = {"os": [LINUX, WIN], "python": ["3.11", "3.12", "3.13"]}
    got = expand_matrix(matrix, exclude=[{"os": WIN, "python": "3.11"}])
    assert len(got) == 5, f"Got {len(got)} combinations, expected 5. An exclude entry removes only combinations that match ALL its keys."
    assert {"os": WIN, "python": "3.11"} not in got, "The excluded combination (windows, 3.11) is still there."
    assert {"os": WIN, "python": "3.12"} in got and {"os": LINUX, "python": "3.11"} in got, "Only the one matching combination may disappear."


def test_exclude_with_fewer_keys_removes_more():
    # Hand trace (chapter predict-the-output): 3 os x 2 python = 6; {os: macos} matches 2 combos -> 4.
    matrix = {"os": [LINUX, WIN, "macos-latest"], "python": ["3.12", "3.13"]}
    got = expand_matrix(matrix, exclude=[{"os": "macos-latest"}])
    assert len(got) == 4, f"Got {len(got)}, expected 4. An entry with only the key os matches EVERY combination with that os (here 2)."
    assert all(c["os"] != "macos-latest" for c in got), "A macOS combination is still in the list."


def test_exclude_that_matches_nothing_and_several_entries():
    matrix = {"os": [LINUX, WIN], "python": ["3.11", "3.12"]}
    assert len(expand_matrix(matrix, exclude=[{"os": "macos-latest"}])) == 4, "An exclude entry that matches nothing must change nothing."
    got = expand_matrix(matrix, exclude=[{"python": "3.11", "os": LINUX}, {"os": WIN, "python": "3.12"}])
    assert got == [{"os": LINUX, "python": "3.12"}, {"os": WIN, "python": "3.11"}], f"Got {got}. Each exclude entry is applied; a combination is removed if ANY entry matches."


def test_include_adds_keys_to_the_matching_combination():
    got = expand_matrix({"python": ["3.11", "3.12"]}, include=[{"python": "3.11", "experimental": True}])
    assert got == [{"python": "3.11", "experimental": True}, {"python": "3.12"}], f"Got {got}. An include entry that matches an existing combination adds its extra keys to it and makes no new job."


def test_include_matches_every_combination_it_fits():
    # Hand trace: {python: 3.12, coverage: True} fits (ubuntu,3.12) and (windows,3.12): both get coverage.
    matrix = {"os": [LINUX, WIN], "python": ["3.11", "3.12"]}
    got = expand_matrix(matrix, include=[{"python": "3.12", "coverage": True}])
    assert len(got) == 4, f"Got {len(got)} combinations, expected 4. The entry matched existing combinations, so nothing is appended."
    withcov = [(c["os"], c["python"]) for c in got if c.get("coverage")]
    assert withcov == [(LINUX, "3.12"), (WIN, "3.12")], f"Got {withcov}. The entry must update EVERY combination it matches, not only the first."


def test_include_without_a_match_is_appended_last():
    matrix = {"os": [LINUX, WIN], "python": ["3.11", "3.12", "3.13"]}
    exclude = [{"os": WIN, "python": "3.11"}]
    include = [{"os": LINUX, "python": "3.14"}]
    got = expand_matrix(matrix, include, exclude)
    assert len(got) == 6, f"Got {len(got)}. 6 in the product, 1 excluded, 1 appended = 6."
    assert got[-1] == {"os": LINUX, "python": "3.14"}, f"Got {got[-1]} as the last item. An include that matches nothing is appended at the END."
    assert got[0] == {"os": LINUX, "python": "3.11"}, "The product order of the surviving combinations comes first."
    assert got[:5] == [{"os": LINUX, "python": v} for v in ("3.11", "3.12", "3.13")] + [{"os": WIN, "python": "3.12"}, {"os": WIN, "python": "3.13"}], \
        f"Got {got[:5]}. The first five are the product minus the excluded one, in product order."


def test_several_includes_keep_their_order():
    got = expand_matrix({"python": ["3.12"]}, include=[{"python": "3.13"}, {"python": "3.11"}])
    assert [c["python"] for c in got] == ["3.12", "3.13", "3.11"], f"Got {got}. Appended includes keep the order of the include list."


def test_exclude_comes_before_include():
    # Hand trace: (3.11) is excluded first; then the include for 3.11 matches nothing, so it is appended.
    got = expand_matrix({"python": ["3.11", "3.12"]}, include=[{"python": "3.11", "extra": 1}], exclude=[{"python": "3.11"}])
    assert got == [{"python": "3.12"}, {"python": "3.11", "extra": 1}], f"Got {got}. Apply exclude first; an include for an excluded combination is a new combination at the end."


def test_include_extra_keys_are_ignored_when_matching():
    # 'experimental' is not an axis: it must not stop the entry from matching (ubuntu, 3.12).
    got = expand_matrix({"os": [LINUX], "python": ["3.12"]}, include=[{"os": LINUX, "python": "3.12", "experimental": True}])
    assert got == [{"os": LINUX, "python": "3.12", "experimental": True}], f"Got {got}. Compare only the keys that are axes; the others are extra data."


def test_arguments_are_not_changed():
    matrix = {"os": [LINUX], "python": ["3.11"]}
    include = [{"python": "3.11", "x": 1}, {"os": WIN, "python": "3.9"}]
    exclude = [{"os": WIN}]
    before = copy.deepcopy((matrix, include, exclude))
    got = expand_matrix(matrix, include, exclude)
    assert (matrix, include, exclude) == before, "The matrix, include or exclude you were given was modified. Build new dicts."
    got[-1]["new"] = 1
    assert "new" not in include[-1], "The appended combination is the very dict of the include list: append a copy (dict(entry))."
