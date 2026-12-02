# A stable dev/test split and a fingerprint

Chapter section 2.6. Tune on the **dev** set; confirm once on the **test** set. A random split changes whenever you add cases, so a case could move from test to dev and leak. Split by **hashing the id** instead, and fingerprint the dataset so two runs can prove they used the same questions. `EvalCase` is given.

- `split_dev_test(cases, test_fraction=0.3, salt="v1")`: for each case, `h = int(sha256((salt + case.id).encode()).hexdigest(), 16) % 1000 / 1000`; the case goes to **test** if `h < test_fraction`, else to **dev**. Return `(dev, test)`, each in the original order.
- `dataset_hash(cases)`: `payload = json.dumps([asdict(c) for c in sorted(cases, key=lambda c: c.id)], sort_keys=True)`; return the **first 12 hex digits** of `sha256(payload.encode()).hexdigest()`. The order of the list must not matter, and changing any field of any case must change the hash.
