## Approach

Group, aggregate, then sort. `sum` skips nulls (an all-null group sums to 0.0). The sort uses two keys with different directions.

## Code

```python
import polars as pl


def revenue_by_country(df):
    return (
        df.group_by("country")
        .agg(pl.col("total").sum().alias("revenue"))
        .sort(["revenue", "country"], descending=[True, False])
    )
```

## Complexity

O(n) to group, plus O(g log g) to sort the g groups.

## Another way

`df.group_by("country", maintain_order=True)` fixes the order of groups by first appearance, but that is not the order asked for here. `sort("revenue", descending=True)` alone leaves ties in an undefined order.
