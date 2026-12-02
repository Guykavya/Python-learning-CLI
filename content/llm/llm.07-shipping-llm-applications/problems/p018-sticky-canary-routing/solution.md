## Approach

Treat the user id as the source of "randomness" and make it **deterministic**: hash it. SHA-256 spreads similar inputs (`user1`, `user2`) evenly over its range, so `% 100` gives a bucket that is uniform and stable. The router then needs only one comparison, `bucket < percent`, and everything you want follows from it:

- **Sticky:** the bucket depends only on the user and the salt, so the model does not change between requests.
- **Monotone:** raising `percent` only adds buckets, so no user moves from the candidate back to the stable model while you widen the rollout.
- **Independent experiments:** another `salt` gives another assignment, so two experiments do not always hit the same users.
- **Rollback and promote** are bookkeeping: one clears the candidate, the other swaps it in.

Validation matters because the router is operated by hand at 3 a.m.: `start_canary(model, 250)` or `start_canary(stable_id, 10)` is a typo, and refusing it with `ValueError` (without changing anything) is better than starting a strange experiment. `bool` is a subclass of `int`, so `True` needs its own check.

## Code

```python
def sticky_bucket(user_id, salt="canary"):
    return int(hashlib.sha256((salt + user_id).encode("utf-8")).hexdigest(), 16) % 100


def model_for(self, user_id):
    if self.canary is not None and sticky_bucket(user_id, self.salt) < self.percent:
        return self.canary
    return self.stable

def promote(self):
    if self.canary is None:
        raise ValueError("there is no canary to promote")
    self.stable, self.canary, self.percent = self.canary, None, 0
```

## Complexity

`O(1)` per request (one hash). With 10,000 users the realised split is within about 0.3 points of the target (the test allows 2 points), and the error shrinks with the number of users: a canary of 5 % on 200 users is noisy, which is why a rollout also needs a **minimum number of canary requests** before any decision (chapter section 6.3).

## Another way

Use a **consistent hash ring** or a feature-flag service (a hosted flag system stores the rules and the salt, and gives each user the same answer on every server). For a bad model you can also canary by **request** rather than by user (simpler, not sticky, fine for stateless questions). Combine with a cohort comparison: judge the canary against the stable cohort **in the same period**, not against the global average a small canary barely moves.
