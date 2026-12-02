import pytest

from solution import RepeatTracker, canonical


def test_canonical_ignores_key_order_and_spacing():
    assert canonical({"src": "a", "dst": "b"}) == canonical({"dst": "b", "src": "a"}), "sort the keys: the same call with keys in another order is the same call."
    assert canonical({"a": 1, "b": 2}) == '{"a":1,"b":2}', "compact separators: no spaces, so the text is stable."
    assert canonical({"x": {"z": 1, "y": [2, {"b": 1, "a": 0}]}}) == canonical({"x": {"y": [2, {"a": 0, "b": 1}], "z": 1}}), "nested dicts are sorted too (json.dumps(sort_keys=True) does it)."
    assert canonical({"text": "café"}) != canonical({"text": "cafe"}), "Different text must give a different canonical form: do not ASCII-escape or drop characters (use ensure_ascii=False if needed)."


def test_canonical_keeps_real_differences():
    assert canonical({"path": "inbox"}) != canonical({"path": "inbox/"}), "different values are different calls."
    assert canonical({"n": [1, 2]}) != canonical({"n": [2, 1]}), "list order is part of the value: do not sort lists."


def test_the_nth_identical_request_stops():
    t = RepeatTracker(max_repeats=3)
    assert t.record("list_dir", {"path": "inbox"}) is False, "1st request: fine."
    assert t.record("list_dir", {"path": "inbox"}) is False, "2nd request: still fine (a retry after an error is normal)."
    assert t.record("list_dir", {"path": "inbox"}) is True, "3rd identical request with max_repeats=3: stop the run BEFORE running it."
    assert t.count("list_dir", {"path": "inbox"}) == 3, "count must report how many times this exact call was recorded so far (3)."


def test_key_order_does_not_hide_a_loop():
    t = RepeatTracker(max_repeats=2)
    t.record("move", {"src": "a", "dst": "b"})
    assert t.record("move", {"dst": "b", "src": "a"}) is True, "the same move with its keys swapped is the same call."


def test_different_calls_do_not_count():
    t = RepeatTracker(max_repeats=2)
    assert not t.record("search", {"text": "query 1"}) and not t.record("search", {"text": "query 2"}), "different arguments are different calls."
    assert not t.record("read_file", {"path": "inbox"}) and not t.record("list_dir", {"path": "x"}), "A different tool with other arguments is a different call and must not count."
    assert t.record("list_dir", {"path": "x"}) is True, "The second list_dir with the same arguments must be flagged as a repeat when max_repeats is 2."
    assert t.count("search", {"text": "query 1"}) == 1 and t.count("search", {"text": "never asked"}) == 0, "count must be per call: 1 for the query asked once and 0 for one never asked."
    assert not RepeatTracker(2).record("list_dir", {"path": "inbox"}), "the tool name is part of the key: list_dir(inbox) and read_file(inbox) are different."


def test_repeats_need_not_be_consecutive():
    t = RepeatTracker(max_repeats=3)
    seq = [("list_dir", {"path": "inbox"}), ("read_file", {"path": "inbox/todo.txt"})] * 2 + [("list_dir", {"path": "inbox"})]
    stops = [t.record(tool, args) for tool, args in seq]
    assert stops == [False, False, False, False, True], "a model cycling between two calls repeats each one: count over the whole run, not only in a row (chapter 5.7)."


def test_trackers_are_independent_and_limits_are_checked():
    a, b = RepeatTracker(2), RepeatTracker(2)
    a.record("list_dir", {"path": "inbox"})
    assert b.record("list_dir", {"path": "inbox"}) is False, "keep the counts on the instance, not in a class or module variable shared by all runs."
    with pytest.raises(ValueError):
        RepeatTracker(max_repeats=1)
        pytest.fail("max_repeats below 2 would stop every first call: raise ValueError.")
