import ast
import os
import pathlib
import subprocess
import sys

from solution import bucket


def test_the_chapter_values():
    assert [(i, bucket(i)) for i in range(5)] == [(0, 81), (1, 21), (2, 93), (3, 0), (4, 53)], \
        "Chapter values: sha256 of 'churn-canary-1:<id>', first 8 hex characters as an integer, modulo 100."


def test_another_salt_gives_other_buckets():
    assert [bucket(i, salt="churn-canary-2") for i in range(5)] == [4, 26, 41, 25, 51], \
        "The salt is part of the hashed text ('<salt>:<id>'): sha256 of 'churn-canary-2:<id>'."


def test_buckets_are_integers_from_0_to_99():
    values = [bucket(i) for i in range(2000)]
    assert all(isinstance(v, int) and 0 <= v <= 99 for v in values), "bucket returns an int from 0 to 99."
    assert len(set(values)) == 100, "All 100 buckets should occur among 2,000 ids (the hash spreads ids evenly)."


def test_sticky_same_id_same_bucket():
    assert all(bucket(i) == bucket(i) for i in range(500)), "The same id must always give the same bucket."
    assert bucket(7) == bucket("7"), "The id enters the hashed text as text, so 7 and '7' are the same customer."


def test_a_ten_percent_canary_takes_about_ten_percent():
    share = sum(bucket(i) < 10 for i in range(10_000)) / 10_000
    assert 0.08 < share < 0.12, f"A 10% canary should take about 10% of 10,000 ids; yours took {share:.3f}. Is the modulo 100 and the hash spread right?"


def test_widening_the_canary_keeps_the_old_members():
    five = {i for i in range(5000) if bucket(i) < 5}
    twenty_five = {i for i in range(5000) if bucket(i) < 25}
    assert five <= twenty_five and len(twenty_five) > 4 * len(five) * 0.7, "bucket < 5 must be a subset of bucket < 25."


def test_two_salts_are_nearly_independent():
    a = {i for i in range(20_000) if bucket(i) < 5}
    b = {i for i in range(20_000) if bucket(i, salt="churn-canary-2") < 5}
    overlap = len(a & b) / 20_000
    assert overlap < 0.006, f"A new salt must reshuffle: the overlap of two 5% canaries should be near 0.25%, not {overlap:.2%}."


def test_the_same_buckets_in_child_processes_with_different_hash_seeds():
    code = "from solution import bucket; print([bucket(i) for i in range(60)] + [bucket('abc', salt='s')])"
    folder = pathlib.Path(__file__).parent
    outputs = []
    for seed in ("1", "2", "random"):
        env = {**os.environ, "PYTHONHASHSEED": seed}
        r = subprocess.run([sys.executable, "-c", code], cwd=folder, env=env, capture_output=True, text=True, timeout=30)
        assert r.returncode == 0, f"The child process failed: {r.stderr[-300:]}"
        outputs.append(ast.literal_eval(r.stdout.strip()))
    assert outputs[0] == outputs[1] == outputs[2], "The buckets differ between Python processes: you used hash(), which is randomised per process (PYTHONHASHSEED). Use hashlib.sha256."
    assert outputs[0][:5] == [bucket(i) for i in range(5)], "The child process must agree with this process."
