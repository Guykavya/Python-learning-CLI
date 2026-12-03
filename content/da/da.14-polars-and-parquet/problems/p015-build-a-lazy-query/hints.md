## Hint 1

Which function starts a lazy query from a Parquet file? Which of your verbs would force the data to be read if you used `read_parquet` instead? What is the one call that finally runs a LazyFrame?

## Hint 2

```text
build_query:  pl.scan_parquet(path)
                .filter(pl.col("country") == country)
                .group_by("month").agg(pl.col("total").sum().alias("revenue"))
                .sort("month")            # and do NOT call collect here
run_query:    return lazy.collect()
```
