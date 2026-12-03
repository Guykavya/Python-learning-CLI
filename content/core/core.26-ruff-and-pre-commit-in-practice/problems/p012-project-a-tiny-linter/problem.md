# Project: a tiny linter

Build the linter of chapter section 10: four rules, `# noqa`, `select` and `ignore`, and a sorted report. On the
chapter's sample file it gives exactly the same findings as the real Ruff.

Write `lint(source, select, ignore=(), line_length=88, use_noqa=True)`. `source` is the text of a Python file. It
returns a **sorted list** of `(line, column, code)` tuples (line and column start at 1).

**The four rules**

| Code | Finding | Column |
|---|---|---|
| `E501` | the line is longer than `line_length` characters (`len(line) > line_length`) | `line_length + 1` |
| `W291` | the line has trailing spaces or tabs after a visible character (a line with only whitespace does not count) | just after the last visible character |
| `E711` | `== None` or `!= None` (any spaces between the operator and `None`, `None` as a whole word) | the column of the word `None` |
| `F401` | an imported name that is never used | the column of the name in the import line |

**F401, the regex-lite version.** Only these import lines count: `import a`, `import a, b`, `from m import a, b`.
Lines with parentheses, a star or `as` are ignored. A name is **used** if it appears as a **whole word** in the code
of any line that is **not an import line** (a line that starts, after spaces, with `import` or `from`), not counting
what comes after a `#` comment that is outside quotes. One finding per unused name.

**Settings**

- A rule is reported only if it is **selected**: the longest matching `select` prefix must be strictly longer than the
  longest matching `ignore` prefix (a missing match counts as -1; a tie goes to `ignore`).
- `# noqa` comments (the rules of problem 5, which you may copy) hide findings **on their own line**: a blanket
  `# noqa` hides everything, `# noqa: E501, F401` hides only the listed codes. With `use_noqa=False` they are ignored.

**Example**

```python
lint("if a == None:  \n", ["E"])             # [(1, 9, "E711")]
lint("if a == None:  \n", ["E", "W"])        # [(1, 9, "E711"), (1, 14, "W291")]
lint("if a == None:  # noqa\n", ["E", "W"])  # []
```

(Check the columns by hand: `None` starts after `if a == `, 8 characters, so column 9. `if a == None:` has 13 characters
before the two spaces, so `W291` starts at column 14.) The chapter's sample file is in the tests, with the answer
that Ruff itself gave.
