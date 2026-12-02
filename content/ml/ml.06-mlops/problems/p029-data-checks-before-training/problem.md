# Data checks before training

Chapter section 8.1. Data tests are the cheapest tests in an ML project and they catch the most: they run every time the data
changes, before any training. Write `data_checks(d, ref=None, max_null=0.02, leak_corr=0.95)` for a customers table `d` (a DataFrame
with `customer_id`, `tenure_months`, `monthly_spend`, `support_tickets`, `plan`, `region`, `churned`). (`ref` is kept for a later
drift check; ignore it.) It returns a **list of strings**, one per problem found, in this order, with exactly these formats:

1. **Schema.** If any of the seven columns is missing, return **only** `["schema: missing columns ['region']"]` (the missing names
   sorted, as a Python list) and check nothing else.
2. **Duplicates.** If `customer_id` has duplicates: `f"duplicate customer ids: {n}"`, `n` = the number of duplicated rows
   (`d.customer_id.duplicated().sum()`).
3. **Nulls.** For each column of `tenure_months, monthly_spend, support_tickets, plan, region` (in this order) whose share of nulls is
   **above** `max_null`: `f"null rate of {c} is {share:.0%} (limit {max_null:.0%})"`.
4. **Ranges.** For `tenure_months` in `[0, 600]`, `monthly_spend` in `[0, 10000]`, `support_tickets` in `[0, 500]` (in this order):
   if the minimum or maximum is outside: `f"{c} outside [{lo}, {hi}]: min {min:.2f}, max {max:.2f}"`.
5. **Plans.** Values of `plan` (ignoring nulls) outside `basic, standard, premium`: `f"unknown plans: {sorted(values)}"`.
6. **Churn rate.** If the mean of `churned` is not strictly between 0.05 and 0.60: `f"churn rate {rate:.1%} looks wrong"`.
7. **Leakage.** For each numeric column (`tenure_months, monthly_spend, support_tickets`) whose absolute correlation with `churned` is
   **above** `leak_corr`: `f"{c} is almost the target (corr {corr:.2f}): leakage?"`.

A clean table returns `[]`.

## Example

```python
data_checks(clean)                                            # []
data_checks(clean.rename(columns={"region": "area"}))         # ["schema: missing columns ['region']"]
data_checks(pd.concat([clean, clean.head(300)]))              # ['duplicate customer ids: 300']
```
