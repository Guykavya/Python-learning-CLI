## Hint 1

`split`: compute a number between 0 and 1 from the id (and the salt) and compare it with `test_fraction`. `hash`: turn the cases into one canonical text (sorted, sorted keys) before hashing: why must both orderings be fixed?

## Hint 2

```text
h = int(sha256((salt + id).encode()).hexdigest(), 16) % 1000 / 1000;  test if h < fraction
dataset_hash = sha256(json.dumps([asdict(c) for c in sorted(cases, key=id)], sort_keys=True).encode()).hexdigest()[:12]
```
