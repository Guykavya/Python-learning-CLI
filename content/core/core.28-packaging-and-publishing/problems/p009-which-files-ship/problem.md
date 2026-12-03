# Which files ship?

A build backend decides what goes into an archive with **include** and **exclude** patterns (chapter section 5.4).
Write `select_files(files, include, exclude)`.

- `files` is a list of paths with `/` as separator, such as `"src/app/core.py"` (no path appears twice).
- `include` and `exclude` are lists of patterns.
- Return the list of paths that match **at least one** include pattern and **no** exclude pattern, **sorted** with
  `sorted()` (plain text order).

**The pattern rule** (exactly):

1. A pattern that **ends with `/`** is a **folder** pattern. It matches every path that **starts with** the pattern
   text, that is, everything below that folder at any depth. `"docs/"` matches `docs/a.md` and `docs/x/y.md`. It does
   not match `docs` itself, `mydocs/a.md` or `src/docs/a.md` (the folder is taken from the start of the path).
2. Any other pattern is an `fnmatch` pattern, matched against the **whole path**, **case-sensitively**
   (`fnmatch.fnmatchcase`): `*` matches any text, **and it also matches `/`** (so `src/*` matches
   `src/app/data/x.csv`), `?` matches one character (also `/`), `[abc]` matches one of the listed characters.
3. A pattern matches a path or it does not; there is no "negation" and no special case for hidden files
   (`*` matches `.env` too).

**Excludes win.** A path that matches an include pattern and an exclude pattern is left out. An empty `include`
list selects nothing.

**Example**

```python
files = ["src/greetkit/__init__.py", "src/greetkit/cli.py", "src/greetkit/scratch_notes.txt",
         "tests/test_hello.py", "README.md", ".env", "docs/index.md"]
select_files(files, ["src/*", "README.md"], ["*scratch*"])
# ['README.md', 'src/greetkit/__init__.py', 'src/greetkit/cli.py']
select_files(files, ["*"], [".env", "tests/", "docs/"])
# ['README.md', 'src/greetkit/__init__.py', 'src/greetkit/cli.py', 'src/greetkit/scratch_notes.txt']
```
