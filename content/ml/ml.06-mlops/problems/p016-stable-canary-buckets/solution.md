## Approach

Routing must be a pure function of the customer id and a salt. A cryptographic hash is deterministic, spreads similar inputs evenly
and does not depend on the process. Eight hex characters are a 32-bit number; the remainder modulo 100 is almost uniform (the bias is
about one part in 40 million). A canary of `p` percent is then `bucket < p`, which is **nested**: the 5% group is inside the 25% group,
so a widened canary never moves a customer back to the old model. Changing the salt gives an independent reshuffle, which you want when
you start a **new** experiment so that the same customers are not always the guinea pigs.

## Code

```python
def bucket(customer_id, salt="churn-canary-1"):
    return int(hashlib.sha256(f"{salt}:{customer_id}".encode("utf-8")).hexdigest()[:8], 16) % 100
```

## Complexity

`O(1)` per call: one short hash.

## Another way

Use more digest characters if you need finer shares (basis points: `% 10_000`). Never use `hash()`, `random.random()` per request or
the id's last digit (ids that are assigned in bursts or by region would make the canary biased). An experiment platform also keeps the
salt in the experiment's configuration, so that the assignment can be reproduced later when you analyse the results.
