## Approach

Walk through the six lines one at a time and apply the three checks.

```text
line  text                              checks
1     "x = 1 "           len 6          E501 no; trailing space yes -> 5 visible chars -> 1:6 W291; None no
2     "name = 'Ada'"     len 12         nothing
3     "if x == None:"    len 13         "== None" yes; "None" is at index 8 -> 3:9 E711
4     "    print('a long line of text')" len 32 > 20 -> 4:21 E501
5     "y = 2  "          len 7          trailing spaces -> 5 visible chars -> 5:6 W291
6     "z = x  # fine"    len 13         nothing
```

Four findings were printed, so the last line is `total: 4`.

## Code

Nothing to write for a trace. Run the script afterwards to check yourself.

## Complexity

The linter reads every line once and does a few string operations per line: O(total characters).

## Another way

A real linter does not search the text for `"== None"`. Ruff parses the file into a syntax tree and finds
comparisons whose operator is `==` and whose right side is `None`, so `"a == None"` inside a string is never
reported. The string search in this toy is exactly why the project in section 10 works with plain lines only.
