## Hint 1

Do the sdist and the wheel separately. For each of the ten files, ask two questions in this order: does it match **any**
include pattern, and does it match **any** exclude pattern? A file is kept only for "yes" and "no". Remember that `*`
also matches `/`, so `src/*` reaches files deep inside `src`.

## Hint 2

```
sdist  include: src/*  tests/*  README.md  LICENSE  pyproject.toml     exclude: *scratch*  *.csv
  src/app/__init__.py   include yes, exclude no   -> keep
  src/app/core.py       include yes, exclude no   -> keep
  src/app/scratch.txt   include yes, exclude YES  -> drop
  src/app/data/names.csv  include yes, exclude YES (*.csv) -> drop
  tests/test_core.py    keep      docs/index.md  no include -> drop
  README.md  LICENSE  pyproject.toml   keep       .env  no include -> drop       => count 6, then sort
wheel  include: src/app/*   exclude: *scratch*  tests/*  */data/*
  apply the same questions; then cut "src/" from the names that remain
```
