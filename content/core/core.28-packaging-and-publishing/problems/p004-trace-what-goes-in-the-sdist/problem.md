# Trace: what goes in the sdist?

This is a toy version of what a build backend does (chapter section 5.4): it takes the list of files of a project
and, for each kind of archive, keeps the files that match an **include** pattern and **no exclude** pattern. The
patterns are `fnmatch` patterns: `*` matches any text, **including `/`**, and `?` one character. Matching is
case-sensitive. The wheel does not contain the `src/` folder, so the program cuts it from the printed names.

```python
from fnmatch import fnmatchcase

FILES = [
    "src/app/__init__.py",
    "src/app/core.py",
    "src/app/scratch.txt",
    "src/app/data/names.csv",
    "tests/test_core.py",
    "docs/index.md",
    "README.md",
    "LICENSE",
    "pyproject.toml",
    ".env",
]
RULES = {
    "sdist": (["src/*", "tests/*", "README.md", "LICENSE", "pyproject.toml"], ["*scratch*", "*.csv"]),
    "wheel": (["src/app/*"], ["*scratch*", "tests/*", "*/data/*"]),
}


def matches(path, patterns):
    return any(fnmatchcase(path, pattern) for pattern in patterns)


for kind, (include, exclude) in RULES.items():
    chosen = [p for p in FILES if matches(p, include) and not matches(p, exclude)]
    print(kind, len(chosen))
    for path in sorted(chosen):
        shown = path[len("src/"):] if kind == "wheel" else path
        print("  " + shown)
```

Predict every line the script prints, **without running it**. The names are printed in sorted order (sorting
compares characters by their code: all capital letters come before all lower-case letters, and `.` before letters).

**Example**: with `FILES = ["a.py", "b.txt", "A.md"]` and one rule `(["*"], ["*.txt"])`, the program would print

```text
sdist 2
  A.md
  a.py
```

Write in `answer.txt` all the lines the script prints, in order (the first line of each block, then the file names,
each indented by two spaces, as the program prints them; 10 lines in all).
