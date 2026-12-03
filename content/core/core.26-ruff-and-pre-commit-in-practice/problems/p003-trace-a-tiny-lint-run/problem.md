# Trace: a tiny lint run

This is a toy version of what a linter does (chapter section 3 and 10). It has three checks: a line longer than
`LIMIT` (rule `E501`, column `LIMIT + 1`), trailing spaces (`W291`, column just after the last visible character),
and `== None` (`E711`, column of the word `None`). Columns start at 1.

```python
SOURCE = "\n".join([
    "x = 1 ",
    "name = 'Ada'",
    "if x == None:",
    "    print('a long line of text')",
    "y = 2  ",
    "z = x  # fine",
])
LIMIT = 20


def check(number, line):
    found = []
    if len(line) > LIMIT:
        found.append(f"{number}:{LIMIT + 1} E501")
    if line != line.rstrip():
        found.append(f"{number}:{len(line.rstrip()) + 1} W291")
    if "== None" in line:
        found.append(f"{number}:{line.index('None') + 1} E711")
    return found


total = 0
for number, line in enumerate(SOURCE.splitlines(), start=1):
    for item in check(number, line):
        print(item)
        total += 1
print("total:", total)
```

Line 1 is `x = 1` followed by **one** space; line 5 is `y = 2` followed by **two** spaces. Predict every line the
script prints, **without running it**.

**Example**: if `SOURCE` were only `"a = 1   "` (three trailing spaces), the script would print

```text
1:6 W291
total: 1
```

(`a = 1` has 5 visible characters, so the trailing spaces start at column 6.) Write in `answer.txt` all the lines the
script prints, in order (5 lines).
