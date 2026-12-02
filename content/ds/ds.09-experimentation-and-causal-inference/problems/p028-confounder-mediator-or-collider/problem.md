# Confounder, mediator or collider?

Chapter section 11.8. More covariates are **not** always better. To estimate the **total effect** of a treatment `T` on an outcome `Y`, sketch the causal arrows first:

- a **confounder** causes both `T` and `Y`: adjust (it opens a back-door path);
- a **mediator** lies on the path `T → M → Y`: do **not** adjust (you would remove the effect you are measuring);
- a **collider** is caused by both `T` and `Y`: do **not** adjust (adjusting creates a spurious association);
- a variable that affects only `Y`: harmless to adjust for, and it reduces variance (like CUPED); one that affects only `T`: no need.

Each pair `(a, b)` below is an arrow `a → b`. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
edges = [("age", "T"), ("age", "Y"), ("income", "T"), ("income", "Y"),
         ("T", "engagement"), ("engagement", "Y"),
         ("T", "refund"), ("Y", "refund"),
         ("region", "Y"), ("ad", "T")]
variables = ["age", "income", "engagement", "refund", "region", "ad"]

def parents(v):
    return {a for a, b in edges if b == v}

def children(v):
    return {b for a, b in edges if a == v}

def advice(v):
    if v in children("T") and v in children("Y"):
        return "collider: do not adjust"
    if v in children("T") and "Y" in children(v):
        return "mediator: do not adjust"
    if v in parents("T") and v in parents("Y"):
        return "confounder: adjust"
    if v in parents("Y"):
        return "predicts the outcome only: adjust (harmless, reduces variance)"
    if v in parents("T"):
        return "affects the treatment only: no need to adjust"
    return "unrelated"

for v in variables:
    print(f"{v}: {advice(v)}")
```

## Example

For an extra edge pair `("sleep", "T"), ("sleep", "Y")`, `sleep` is a parent of both `T` and `Y`, so it would print `sleep: confounder: adjust`.

## After you answer

The chapter's simulation: with a true total effect of +6, adjusting for the mediator gives +0.01 and adjusting for the collider gives −0.36. Why does adjusting for a collider create an association that was not there?
