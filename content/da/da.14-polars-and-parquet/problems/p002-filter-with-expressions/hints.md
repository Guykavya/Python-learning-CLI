## Hint 1

Which expression says "this country is in the list"? And what happens to a comparison like `null >= 60`: is it True, False, or something else? What does `filter` do with that?

## Hint 2

```text
cond_total   = pl.col("total") >= min_total
cond_country = pl.col("country").is_in(countries)
return df.filter(cond_total & cond_country)
```
Put each condition in parentheses if you write them inline.
