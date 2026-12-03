## Hint 1

`DataFrame.write_parquet` normally takes a file path. Which argument turns it into a dataset writer that makes one folder per value? What does the folder name look like?

## Hint 2

```text
df.write_parquet(root, partition_by=column)
```
`root` is then a folder, not a file name. Reading back: `pl.scan_parquet(root)` finds the `column=value` folders by itself.
