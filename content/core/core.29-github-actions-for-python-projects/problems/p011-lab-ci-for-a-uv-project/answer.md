**The workflow.** The file of the statement is the answer (with your own typos fixed); write it in full:

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - uses: astral-sh/setup-uv@v6
        with:
          enable-cache: true
      - name: Install the locked dependencies
        run: uv sync --locked
      - name: Ruff check
        run: uv run ruff check
      - name: Ruff format check
        run: uv run ruff format --check
      - name: Tests
        run: uv run pytest -q
```

It has `permissions: contents: read` (least privilege), the checkout (without it the runner has no code), uv with its
cache, and then the same four commands you type locally. `actionlint` prints nothing for this file (we ran it on this
exact file). If you typed `runs_on:`, it reports an unexpected key and names the line.

**Locally.** With the tests passing, `uv run ruff check` prints `All checks passed!`, `uv run ruff format --check` reports
that the files are already formatted, and `uv run pytest -q` ends with `1 passed`. After the change to `a - b`, the same
local run ends with `1 failed` and the line `assert -1 == 5` (we ran this ourselves).

**The red step.** In the run, the failing step is **Tests** (the step that runs `uv run pytest -q`). Its log ends with the same
failure you see locally: the assertion line (`assert -1 == 5` in a run on this code) and the summary `1 failed`. The line of
**your** log will name your own file and line. All the steps before it (checkout, setup-uv, install, the two Ruff
steps) stay green, because they ran first. Steps after the red one are **skipped**, because a step without `if:` runs only
when everything before it succeeded (`success()`); here there are none after it, but a step with `if: always()` would still run.
After the fix, the next run is green again.

**Self-check list.** You are done when all of these are true:

- [ ] The four commands (`uv sync --locked`, `uv run ruff check`, `uv run ruff format --check`, `uv run pytest -q`) passed locally before the first push
- [ ] `uvx --from actionlint-py actionlint .github/workflows/ci.yml` printed nothing for the final file, and you saw its message for the deliberate typo
- [ ] `uv.lock` is committed, and the workflow starts with `permissions: contents: read`
- [ ] (online) the first run is green, with every step ticked
- [ ] (online) after the `a - b` change the run is red, you can name the failing step (**Tests**), and the first red step is the one you opened first
- [ ] (online) after the fix the run is green again
- [ ] No token, password or secret is in the workflow, in `answer.md` or in the repository, and `authors` holds nothing you want to keep private

**Checklist: your answer should mention**
- [ ] ★ The final `ci.yml` with checkout, setup-uv, `uv sync --locked`, `ruff check`, `ruff format --check` and `pytest`, and `permissions: contents: read`
- [ ] ★ The failing step by name (the pytest step, called Tests) and the line of the log that explains it, taken from your own run (or "offline: I did not push")
- [ ] The commands in `run:` are the commands you run locally, so run them locally first, and run `actionlint` before a push
- [ ] The steps after the red one are skipped (a step has an invisible `success()`), unless they have `if: always()`
- [ ] `uv.lock` must be committed because of `--locked`; no secret is needed in this workflow

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
