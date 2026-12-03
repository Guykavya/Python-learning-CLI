import copy

import pytest

from solution import job_levels


def test_chapter_example():
    # Hand trace: docs, lint need nothing (level 1); test needs lint (2); build needs lint and test (3); announce needs build (4).
    jobs = {"lint": [], "test": ["lint"], "build": ["lint", "test"], "announce": ["build"], "docs": []}
    got = job_levels(jobs)
    assert got == [["docs", "lint"], ["test"], ["build"], ["announce"]], f"Got {got}. Level 1 = jobs with no needs (sorted); a job comes one level after the LAST of its needs."


def test_no_jobs_and_one_job():
    assert job_levels({}) == [], "No jobs means no levels: return []."
    assert job_levels({"only": []}) == [["only"]], "One job without needs is one level with one job."


def test_independent_jobs_share_one_level_sorted():
    got = job_levels({"zeta": [], "alpha": [], "mid": ()})
    assert got == [["alpha", "mid", "zeta"]], f"Got {got}. Jobs that need nothing start together; sort the names inside the level (tuples of needs are allowed)."


def test_diamond():
    # Hand trace: base (1); left and right need base (2); top needs left and right (3).
    jobs = {"top": ["left", "right"], "left": ["base"], "right": ["base"], "base": []}
    got = job_levels(jobs)
    assert got == [["base"], ["left", "right"], ["top"]], f"Got {got}. The two middle jobs run in parallel after base; top waits for both."


def test_late_level_for_a_job_with_a_short_and_a_long_need():
    # Hand trace: a (1), b needs a (2), c needs b (3), d needs a and c (4): d waits for the LONGEST chain.
    jobs = {"d": ["a", "c"], "c": ["b"], "b": ["a"], "a": []}
    got = job_levels(jobs)
    assert got == [["a"], ["b"], ["c"], ["d"]], f"Got {got}. d needs a (level 1) and c (level 3), so it goes in level 4, not level 2."


def test_unknown_need_names_job_and_need():
    with pytest.raises(ValueError) as info:
        job_levels({"lint": [], "deploy": ["tests"]})
    message = str(info.value)
    assert "deploy" in message and "tests" in message, f"Message was {message!r}. Name the job that has the bad need AND the unknown name it needs."


def test_unknown_need_is_not_reported_as_a_cycle():
    with pytest.raises(ValueError) as info:
        job_levels({"alpha": ["ghost"]})
    assert "cycle" not in str(info.value), "A need that is not a job is a typo, not a cycle: check the names before you look for a cycle."


def test_cycle_names_the_jobs_involved():
    # Hand trace: gamma is placed in level 1. alpha and beta wait for each other: nothing is ready, remaining = alpha, beta.
    with pytest.raises(ValueError) as info:
        job_levels({"alpha": ["beta"], "beta": ["alpha"], "gamma": []})
    message = str(info.value)
    assert "alpha" in message and "beta" in message, f"Message was {message!r}. Name the jobs of the cycle."
    assert "gamma" not in message, f"Message was {message!r}. gamma was placed in a level: it is not involved in the cycle."


def test_job_that_needs_itself_is_a_cycle():
    with pytest.raises(ValueError) as info:
        job_levels({"loop": ["loop"]})
    assert "loop" in str(info.value), "A job that needs itself can never start: raise ValueError naming it."


def test_cycle_message_includes_jobs_waiting_behind_it():
    # Hand trace: start (1). a needs b, b needs a: stuck. after needs a: waits behind the cycle, never placed.
    jobs = {"start": [], "a1": ["b1"], "b1": ["a1"], "after": ["a1"]}
    with pytest.raises(ValueError) as info:
        job_levels(jobs)
    message = str(info.value)
    for name in ("a1", "b1", "after"):
        assert name in message, f"Message was {message!r}. {name!r} could not be placed, so the message must name it."
    assert "start" not in message, f"Message was {message!r}. 'start' was placed in level 1 and is not involved."


def test_argument_is_not_changed():
    jobs = {"b": ["a"], "a": []}
    before = copy.deepcopy(jobs)
    job_levels(jobs)
    assert jobs == before, "The dict you were given was changed. Work on a copy of the needs."
