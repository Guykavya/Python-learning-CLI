# Explain: secrets and fork pull requests

A public project has this workflow, and a stranger opens a pull request **from a fork** that changes the workflow file
so that one step runs `echo ${{ secrets.PYPI_TOKEN }}` (chapter section 6).

```yaml
on: pull_request
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
      - run: uv run pytest -q
```

Write an explanation in your own words (about 10 to 15 sentences, in `answer.md`) that answers these questions:

1. **Why is the secret not in the log?** What exactly does GitHub do for a pull request from a fork, and what is the
   reason behind the rule (whose code runs)? What would the step print?
2. **`pull_request` or `pull_request_target`?** What is different about the second one (which workflow file runs, are
   the secrets available, what can the token do)? Which one would you pick for tests and lint, and which for a job that
   only adds a label to the pull request?
3. **The classic mistake.** What combination with `pull_request_target` is dangerous, and why does it let a stranger read
   your secrets?
4. **Least privilege.** What do you write at the top of every workflow, and how do you give more rights to one job only?
   Why is masking in the logs *not* a protection?
5. **Pinned actions.** Why is `uses: some/action@main` worse than `@v5`, and `@v5` worse than a commit hash?

Answer from your understanding first, then compare with the model answer.
