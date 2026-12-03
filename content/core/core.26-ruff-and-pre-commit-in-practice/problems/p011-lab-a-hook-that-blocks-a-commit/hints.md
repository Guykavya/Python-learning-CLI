## Hint 1

pre-commit has two jobs, and they happen at different times. What does `pre-commit install` do, and when do the hooks
run after that? When a hook exits with an error, what does git do with the commit, and what would
`git log` show for a repository whose only commit was refused? Read the output of the failed run from the top: each
hook prints one line with its name and a result word.

## Hint 2

```
git init ; git config --local user.name ... ; git config --local user.email ...
(write .pre-commit-config.yaml, ruff.toml, bad.py)
uvx pre-commit install              # writes .git/hooks/pre-commit
git add -A ; git commit -m "..."    # the hook runs: "ruff check ... Failed", commit refused
git log --oneline                   # no commits yet
(edit bad.py: delete "import os", use "is None")
git add -A ; git commit -m "..."    # "ruff check ... Passed", commit made
git log --oneline
```
