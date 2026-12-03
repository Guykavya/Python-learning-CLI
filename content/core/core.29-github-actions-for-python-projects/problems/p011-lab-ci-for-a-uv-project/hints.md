## Hint 1

For step 1: each step is either a ready-made action (`uses:`) or one command you could type yourself (`run:`). Which is
which, and what would the machine be missing without the first one? For the run on GitHub:
which step turned red first, and what does the **last** part of its log say? A green step before it is only a witness.

## Hint 2

```
uses: actions/checkout@v5                    # the runner starts empty: this puts your code on it
locally, in order:  uv sync --locked && uv run ruff check && uv run ruff format --check && uv run pytest -q
lint the file:      uvx --from actionlint-py actionlint .github/workflows/ci.yml
push (your own repo): git add . && git commit -m "Add CI" && git remote add origin <YOUR repository address> && git push -u origin main
read the run:       Actions tab -> the run -> the job -> the first red step -> the last lines of its log
```
