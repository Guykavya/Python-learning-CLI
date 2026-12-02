# Stable assignment by hashing

Chapter section 2.3. Assignment to an arm must be **random-like**, **stable** (the same user always sees the same arm, without a stored table) and **independent between experiments**. The standard solution hashes the user id together with an experiment-specific **salt**.

Write:

1. `bucket(user_id, salt, n_buckets=1000)`: the text `f"{salt}:{user_id}"` encoded as UTF-8, hashed with **`hashlib.sha256`**; take the **first 12 hexadecimal digits** of the digest as an integer, and return it modulo `n_buckets`.
2. `arm(user_id, salt, treatment_share=0.5)`: `"treatment"` if `bucket(user_id, salt)` (with the default 1,000 buckets) is **below** `treatment_share * 1000`, else `"control"`.

**Do not use Python's built-in `hash()`**: it is salted per process, so the same user would land in different arms after a restart. The tests run your code in two fresh processes with different hash seeds.

## Example

```text
bucket(7, "checkout-v2") is always the same number, in every run and on every machine
arm(7, "checkout-v2") and arm(7, "new-search") are independent draws
```
