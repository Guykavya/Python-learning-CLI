# Dates and weekly counts

Chapter section 6. Dates usually arrive as text. `str.to_date(format, strict=False)` turns text into a `Date` and gives **null** for anything that does not fit (with the default `strict=True` one bad value raises an error). `dt.truncate("1w")` moves a date back to the **Monday** of its week.

Write `weekly_counts(df)`. The frame has a text column `ordered` (format `YYYY-MM-DD`; some values are not valid dates, and some are null). Return a frame with the columns `week` (a `Date`: the Monday of the week) and `orders` (how many rows fall in that week), **sorted by week ascending**. Rows whose text is not a valid date are **not counted** anywhere. The input must not be changed.

## Example

```python
df = pl.DataFrame({"ordered": ["2026-01-05", "2026-01-07", "oops", "2026-01-12"]})
weekly_counts(df).to_dicts()
# [{'week': datetime.date(2026, 1, 5), 'orders': 2}, {'week': datetime.date(2026, 1, 12), 'orders': 1}]
```
