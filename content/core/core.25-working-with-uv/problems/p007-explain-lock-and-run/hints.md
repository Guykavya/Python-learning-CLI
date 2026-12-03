## Hint 1

For question 1, think about two people cloning the project a month apart. What does the range
`>=2.31,<3` allow? What would each of them install if there were no lock? For question 2, ask what
`activate` really changes, and what can go wrong because a human has to remember it.

## Hint 2

```
Q1: pyproject.toml = ranges (accepts)    uv.lock = exact versions + hashes, every package, all platforms
    commit both; .venv is rebuilt from the lock -> not committed
    no lock -> each clone resolves again -> different versions on different days
Q2: activate = changes PATH of this terminal; easy to forget / wrong env
    uv run = find project -> sync .venv to uv.lock -> run command with .venv python; terminal untouched
```
