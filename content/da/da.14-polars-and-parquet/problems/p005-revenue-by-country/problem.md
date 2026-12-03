# Revenue by country

Chapter section 4. `group_by("country").agg(...)` gives one row per group. Polars does **not** promise any order of the groups, so a result you want in a fixed order needs an explicit `sort`.

Write `revenue_by_country(df)`. The frame has the columns `country` and `total` (`total` may contain nulls). Return a frame with exactly two columns, `country` and `revenue` (the sum of `total` for that country; nulls are skipped, so a country whose totals are all null has revenue `0.0`). Sort it by `revenue` **descending**, and by `country` **ascending** to break ties. The input must not be changed.

## Example

```python
df = pl.DataFrame({"country": ["DE", "FR", "DE"], "total": [10.0, 5.0, 20.0]})
revenue_by_country(df).to_dicts()
# [{'country': 'DE', 'revenue': 30.0}, {'country': 'FR', 'revenue': 5.0}]
```
