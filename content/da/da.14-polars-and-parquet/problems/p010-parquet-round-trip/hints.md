## Hint 1

Which DataFrame method writes a Parquet file, and which function reads one? If you return `df`, has the data ever gone through the file?

## Hint 2

```text
df.write_parquet(path)
return pl.read_parquet(path)
```
