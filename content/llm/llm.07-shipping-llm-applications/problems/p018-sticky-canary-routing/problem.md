# Sticky canary routing

Chapter section 6.3. Even a candidate model that passes the golden set deserves a **gradual rollout**, because the golden set is small and real traffic is not. A **canary** sends a percentage of users to the candidate and everybody else to the stable model. Two details make it work:

- **Stickiness.** Each user is assigned by a **hash of their id**, so the same user always lands on the same version: no flipping between two models from one request to the next, and a clean comparison between the two groups. A random choice per request would be neither.
- **Control.** You can **promote** the candidate (it becomes the stable model), or **roll back** (everybody back on the stable model) in one call.

`starter.py` gives you the skeleton. Write `sticky_bucket` and `ModelRouter`.

## `sticky_bucket(user_id, salt="canary")`

Returns an integer from 0 to 99, always the same for the same input: `int(sha256((salt + user_id).encode("utf-8")).hexdigest(), 16) % 100`. (Python's `hash()` is **not** stable between runs for strings, so it cannot be used.) The `salt` makes a second experiment independent of the first: with another salt the same users are shuffled.

## `ModelRouter(stable, salt="canary")`

| member | behaviour |
|---|---|
| `stable` | the id of the stable model (attribute) |
| `canary`, `percent` | the candidate id (or `None`) and the percentage of users that get it (0 when there is no canary) |
| `model_for(user_id)` | the canary id if a canary is running and `sticky_bucket(user_id, salt) < percent`, else the stable id |
| `start_canary(model_id, percent)` | start (or replace) a canary. `ValueError` if `percent` is not an `int` from 0 to 100, or if `model_id` equals the stable id |
| `promote()` | the canary becomes `stable`, the canary is cleared, `percent` becomes 0. `ValueError` if there is no canary |
| `rollback()` | clear the canary and the percentage; the stable model is unchanged (harmless when no canary is running) |

Because the test is `bucket < percent`, raising the percentage only **adds** users to the canary: a user who got the candidate at 10 % still has it at 20 %.

## Example

```python
router = ModelRouter("chat@2025-01-15")
router.model_for("ana")                      # 'chat@2025-01-15'   (no canary yet)
router.start_canary("chat@2025-06-10", 20)
router.model_for("ana")                      # the same answer every time you ask: sticky
router.rollback()
router.model_for("ana")                      # 'chat@2025-01-15'
```
