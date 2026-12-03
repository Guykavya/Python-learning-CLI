## Approach

Prepare the repository, install the hook, provoke a failure on purpose, read the report, fix, and commit again.
The point is to see that the hook is a gate: the first commit **does not exist** until the check passes.

## Code

See the command list at the top of `answer.md`.

## Complexity

Not applicable.

## Another way

`git commit --no-verify` skips the hooks. It is useful in a real emergency, but it removes the safety net,
so CI should run the same Ruff checks (core.29) as a second gate. You can also put `args: [--fix]` on the
`ruff-check` hook so that safe fixes are applied for you; pre-commit then reports the hook as failed
("files were modified") and you stage the changes and commit again.
