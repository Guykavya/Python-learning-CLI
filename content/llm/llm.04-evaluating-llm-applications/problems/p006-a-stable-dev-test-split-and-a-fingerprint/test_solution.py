import hashlib
import json
import random
from dataclasses import asdict, replace

from solution import EvalCase, dataset_hash, split_dev_test


def cases(n=60):
    return [EvalCase(f"c{i:03d}", f"Question {i}?", True, "doc", f"phrase {i}", ("normal",)) for i in range(n)]


def test_the_rule_is_exactly_the_hash_of_the_id():
    dev, test = split_dev_test(cases(), 0.3, "v1")
    for c in test:
        assert int(hashlib.sha256(("v1" + c.id).encode()).hexdigest(), 16) % 1000 / 1000 < 0.3, f"case {c.id!r} is in the test side but its hash fraction is not below 0.3: use sha256 of salt + id."
    for c in dev:
        assert int(hashlib.sha256(("v1" + c.id).encode()).hexdigest(), 16) % 1000 / 1000 >= 0.3, f"case {c.id!r} is in the dev side but its hash fraction is below 0.3: check the comparison and the salt."
    assert len(dev) + len(test) == 60 and 8 <= len(test) <= 28, "about 30% of 60 cases (the hash is uniform)."
    assert [c.id for c in dev] == sorted(c.id for c in dev), "keep the original order."


def test_adding_cases_never_moves_an_old_one():
    old = cases(40)
    dev0, test0 = split_dev_test(old)
    new = old + [EvalCase(f"new{i}", f"New {i}?", True, "doc", f"n{i}") for i in range(20)]
    dev1, test1 = split_dev_test(new)
    assert {c.id for c in test0} <= {c.id for c in test1} and {c.id for c in dev0} <= {c.id for c in dev1}, "a case's side depends only on its id and the salt."


def test_the_salt_reshuffles_and_the_fraction_is_respected():
    a = {c.id for c in split_dev_test(cases(200), 0.3, "v1")[1]}
    b = {c.id for c in split_dev_test(cases(200), 0.3, "v2")[1]}
    assert a != b, "A different salt must give a different split."
    assert len(split_dev_test(cases(200), 0.0)[1]) == 0 and len(split_dev_test(cases(200), 1.0)[0]) == 0, "A fraction of 0.0 must put no case in test and a fraction of 1.0 must put none in dev."


def test_the_hash_ignores_order_and_sees_every_field():
    cs = cases(10)
    h = dataset_hash(cs)
    shuffled = cs[:]
    random.Random(0).shuffle(shuffled)
    assert dataset_hash(shuffled) == h and len(h) == 12 and all(ch in "0123456789abcdef" for ch in h), "The fingerprint must not depend on case order and must be 12 lowercase hex characters."
    for change in ({"question": "Question 3 changed?"}, {"gold_phrase": "other"}, {"answerable": False}, {"tags": ("paraphrased",)}, {"source": "synthetic"}):
        edited = cs[:]
        edited[3] = replace(edited[3], **change)
        assert dataset_hash(edited) != h, f"changing {list(change)} must change the fingerprint."
    assert dataset_hash(cs[:-1]) != h, "a missing case changes it too."


def test_the_exact_recipe():
    cs = cases(5)
    payload = json.dumps([asdict(c) for c in sorted(cs, key=lambda c: c.id)], sort_keys=True)
    assert dataset_hash(cs) == hashlib.sha256(payload.encode()).hexdigest()[:12], "Use exactly the recipe: sort by id, json.dumps of asdict with sort_keys=True, sha256, first 12 hex characters."
