## Hint 1

Make a small table with one row per line of `SOURCE`: the line number, its length, and whether it has trailing spaces
or `== None`. Which lines are longer than 20 characters? For a trailing-space line, how many visible characters does
it have after `rstrip()`, and which column is the next one?

## Hint 2

```
line 1  "x = 1 "                    len 6   rstrip -> "x = 1" (5)   -> W291 at column 6
line 2  "name = 'Ada'"               len 12  nothing
line 3  "if x == None:"              "None" starts at index 8 -> column 9   -> E711
line 4  "    print('a long ...')"     len > 20  -> E501 at column 21
line 5  "y = 2  "                    rstrip -> "y = 2" (5)         -> W291 at column 6
line 6  "z = x  # fine"              len 13, no trailing space
total counts every item printed
```
