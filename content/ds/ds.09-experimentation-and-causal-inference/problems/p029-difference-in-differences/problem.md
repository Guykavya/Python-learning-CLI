# Difference in differences

Chapter section 11.9. A policy is introduced in some stores (**treated**) but not in others (**control**). Comparing treated stores before and after mixes the effect with the time trend; comparing treated with control after the policy mixes it with the stores' pre-existing level difference. **Difference-in-differences** compares the **change** over time in the treated with the change in the control. The assumption is **parallel trends**: without the policy both groups would have changed by the same amount.

Write `did(df)` for a DataFrame with the columns `treated` (0/1), `post` (0/1: after the policy starts) and `y` (the outcome of one store in one week). Compute the four group means `m[treated][post]` and return a dict with:

- `did` = `(m[1][1] − m[1][0]) − (m[0][1] − m[0][0])`;
- `post_difference` = `m[1][1] − m[0][1]` (treated minus control after: biased by the level gap);
- `before_after_treated` = `m[1][1] − m[1][0]` (biased by the common trend).

The tests use a panel of 80 stores (40 treated, 12 weeks, the policy starts in week 6) with a **true effect of +6**, a common trend of +1.5 a week and a level 12 higher in the treated stores.

## Example

```text
means: control 100 -> 110, treated 112 -> 130:   did = (130 - 112) - (110 - 100) = 8,   post difference 20,   before/after of the treated 18
```
