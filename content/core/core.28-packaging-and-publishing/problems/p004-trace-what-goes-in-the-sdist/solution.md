## Approach

Run the two questions on every file, once per archive. The count line is the number of kept files, and the names are
printed after sorting (for the wheel the sorting happens **before** the `src/` is cut, which does not change the order
here).

```text
file                      sdist (include / exclude)        wheel (include / exclude)
src/app/__init__.py       yes / no   -> keep               src/app/* yes / no   -> keep
src/app/core.py           yes / no   -> keep               yes / no   -> keep
src/app/scratch.txt       yes / *scratch* -> drop          yes / *scratch* -> drop
src/app/data/names.csv    yes / *.csv -> drop              yes / */data/* -> drop
tests/test_core.py        tests/* yes / no -> keep         no include -> drop
docs/index.md             no include -> drop               no include -> drop
README.md                 yes / no   -> keep               no include -> drop
LICENSE                   yes / no   -> keep               no include -> drop
pyproject.toml            yes / no   -> keep               no include -> drop
.env                      no include -> drop               no include -> drop
```

The sdist keeps 6 files; sorted by character code: `LICENSE` (capital L), `README.md` (capital R), then the
lower-case names `pyproject.toml`, `src/...`, `tests/...`. The wheel keeps 2 files, printed without `src/`.

```text
sdist 6
  LICENSE
  README.md
  pyproject.toml
  src/app/__init__.py
  src/app/core.py
  tests/test_core.py
wheel 2
  app/__init__.py
  app/core.py
```

## Code

Nothing to write for a trace. The output above comes from really running the script. Run it yourself afterwards.

## Complexity

O(files x patterns) pattern checks per archive.

## Another way

Real backends use a path-aware glob (`**` crosses folders, a single `*` does not) and have defaults for what is
included (the package folder, the readme, the licence). Chapter section 5.4 lists a real build for that reason:
**after every change, list the archive and read it.**
