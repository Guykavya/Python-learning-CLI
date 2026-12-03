## Hint 1

For each join type, which rows of `orders` survive, and can one order appear twice in the result? What does a null `user_id` match?

## Hint 2

```text
counts = {}
for how in ["inner", "left", "anti", "semi"]:
    counts[how] = orders.join(users, on="user_id", how=how).height
return counts
```
`height` is the number of rows (an int).
