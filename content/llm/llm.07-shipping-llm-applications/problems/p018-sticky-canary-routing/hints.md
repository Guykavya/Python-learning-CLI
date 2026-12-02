## Hint 1

How can you give every user a number from 0 to 99 that is the same today, tomorrow and on another server, and spread evenly over the numbers? Why is `random.random()` per request the wrong tool, and why is Python's `hash("ana")` also wrong (run it twice in two separate Python sessions)?

## Hint 2

Hash the text `salt + user_id` with `hashlib.sha256`, read the hexadecimal digest as a big integer with `int(digest, 16)`, and take the remainder modulo 100. Then a user is in the canary when their bucket is **below** the percentage: 20 % means buckets 0 to 19. The router only holds three facts (`stable`, `canary`, `percent`); `promote` and `rollback` just rearrange them.

## Hint 3

```text
sticky_bucket(user, salt) = int(sha256((salt + user).encode("utf-8")).hexdigest(), 16) % 100
model_for(user): canary if canary is not None and sticky_bucket(user, self.salt) < percent else stable
start_canary(model, percent): validate (int 0..100, not a bool, model != stable) then store both
promote(): need a canary; stable, canary, percent = canary, None, 0
rollback(): canary, percent = None, 0
```
