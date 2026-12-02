## Approach

A cryptographic hash behaves like a random number that is **the same every time for the same input**. Putting the experiment's salt in the input makes the assignments of different experiments independent; no table has to be stored and a returning user never changes arm.

## Code

```python
import hashlib


def bucket(user_id, salt, n_buckets=1000):
    digest = hashlib.sha256(f"{salt}:{user_id}".encode("utf-8")).hexdigest()
    return int(digest[:12], 16) % n_buckets


def arm(user_id, salt, treatment_share=0.5):
    return "treatment" if bucket(user_id, salt) < treatment_share * 1000 else "control"
```

## Cost

`O(1)` per user.

## Another way

`random.choice` at each request gives a returning user a different page each time and needs a stored table to be stable. The chapter's check: 200,000 ids give a 50.02% treatment share, a correlation of 0.0004 between two salts, and 25.08% in both treatments (independence would give 25%).
