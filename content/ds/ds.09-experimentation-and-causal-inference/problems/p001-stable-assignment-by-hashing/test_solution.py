import hashlib
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

from solution import arm, bucket


def expected_bucket(user_id, salt, n=1000):
    return int(hashlib.sha256(f"{salt}:{user_id}".encode()).hexdigest()[:12], 16) % n


def test_the_exact_recipe():
    for u in (0, 7, 12345, "abc-9"):
        assert bucket(u, "checkout-v2") == expected_bucket(u, "checkout-v2"), "sha256 of f'{salt}:{user_id}', first 12 hex digits as an integer, modulo n_buckets."
    assert bucket(5, "x", n_buckets=10) == expected_bucket(5, "x", 10) and 0 <= bucket(5, "x", n_buckets=10) < 10, "n_buckets is a parameter."


def test_same_user_same_arm_in_a_fresh_process():
    code = "import solution; print([solution.arm(i, 'checkout-v2') for i in range(200)])"
    folder = str(Path(__file__).parent)
    outs = []
    for seed in ("1", "2024"):
        env = {**os.environ, "PYTHONHASHSEED": seed}
        outs.append(subprocess.run([sys.executable, "-c", code], cwd=folder, env=env, capture_output=True, text=True, timeout=60).stdout.strip())
    here = str([arm(i, "checkout-v2") for i in range(200)])
    assert outs[0] == outs[1] == here and here.startswith("["), "the arm of a user must not change between processes: hash() is salted per process, hashlib is not."


def test_shares_and_independence():
    ids = range(100_000)
    a1 = np.array([arm(i, "checkout-v2") == "treatment" for i in ids])
    a2 = np.array([arm(i, "new-search") == "treatment" for i in ids])
    assert abs(a1.mean() - 0.5) < 0.01 and abs(a2.mean() - 0.5) < 0.01, "a 50/50 split must be within 1 point on 100,000 ids."
    assert abs((a1 & a2).mean() - 0.25) < 0.01 and abs(np.corrcoef(a1, a2)[0, 1]) < 0.02, "two experiments with different salts must be independent."
    assert np.array_equal(a1, np.array([arm(i, "checkout-v2") == "treatment" for i in ids])), "the same salt gives the same split."
    assert not np.array_equal(a1, a2), "a different salt reshuffles the users."


def test_other_shares():
    ids = range(50_000)
    share = np.mean([arm(i, "promo", 0.2) == "treatment" for i in ids])
    assert abs(share - 0.2) < 0.01, "treatment_share = 0.2 puts about 20% of the users in treatment."
    buckets = {bucket(i, "s", 10) for i in range(2000)}
    assert buckets == set(range(10)), "all buckets are used."
