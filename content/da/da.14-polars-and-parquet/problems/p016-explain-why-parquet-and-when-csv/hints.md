## Hint 1

Imagine a query that needs 2 of 20 columns and only the rows of one country. In a CSV, which bytes must you read? In a file that stores each column separately with min and max values per block, which bytes can you skip?

## Hint 2

```text
layout:   file = row groups -> column chunks -> pages; footer = schema + row counts + min/max per chunk
reasons:  1) column pruning  2) skip row groups by statistics  3) typed + compressed (small, no parsing)
CSV wins: tiny files / human readable / any tool opens it / exchange with people / append a line by hand
partition: folders col=value, skip whole files; bad when the column has thousands of values (tiny files)
```
