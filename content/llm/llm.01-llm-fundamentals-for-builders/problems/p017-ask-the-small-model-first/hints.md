## Hint 1

Write the decision as one small helper: "acceptable" means the reply ended normally **and** the validator found nothing. Then the flow is: call small; if acceptable, stop; else call large. Where do the costs come from?

## Hint 2

```text
r1 = small.complete(...);  cost = call_cost(r1 usage, price_small)
if acceptable(r1): return {... model small, escalated False, valid True}
r2 = large.complete(...);  cost += call_cost(r2 usage, price_large);  return {... model large, escalated True, valid acceptable(r2)}
```
