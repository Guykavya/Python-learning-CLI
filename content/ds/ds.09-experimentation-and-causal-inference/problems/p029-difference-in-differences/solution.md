## Approach

The control group's change estimates what would have happened to the treated group **without** the policy (that is the parallel-trends assumption); subtracting it from the treated group's change leaves the policy's effect. Level differences between the groups cancel because each group is compared with itself.

## Code

```python
import pandas as pd


def did(df):
    m = df.groupby(["treated", "post"])["y"].mean()
    before_after = float(m[1, 1] - m[1, 0])
    return {"did": before_after - float(m[0, 1] - m[0, 0]), "post_difference": float(m[1, 1] - m[0, 1]), "before_after_treated": before_after}
```

## Cost

One group-by.

## Another way

The chapter's data: treated before/after +14.90 (includes the +9 time trend), treated versus control after +18.23 (includes the +12 level gap), difference-in-differences +5.96 (truth +6.0); the regression form `y ~ treated + post + treated:post` gives the same coefficient with a standard error of 0.53 **clustered by store** (repeated weeks of one store are correlated). Check the assumption you can check: **flat pre-trends** (the weekly treated-minus-control gap before the policy: standard deviation 0.83) and run a **placebo** with a fake start date.
