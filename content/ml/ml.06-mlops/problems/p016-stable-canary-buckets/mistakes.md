- **`hash(f"{salt}:{customer_id}") % 100`**: works in one process, gives different buckets after a restart. The child-process test
  catches it.
- **`random.randint(0, 99)`** per request: the same customer sees both models, the split is not reproducible.
- **Taking all 64 hex characters** with `int(digest, 16) % 100`: also deterministic and still 0 to 99 (a valid variant), but it breaks
  the chapter's first values, which the statement fixes (first 8 characters).
- **Leaving out the salt** (`customer_id` only): two experiments would use the same customers.
- **`customer_id % 100`**: not a hash; ids handed out in bursts or by region make the canary a biased slice.
- **Forgetting `.encode()`**: `hashlib.sha256` needs bytes.
