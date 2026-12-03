**Why the formatter goes last.** `ruff check --fix` edits the file: it removes an unused import, adds an `if`,
rewrites an expression. After such an edit the layout can be uneven: an extra blank line where the import used to
be, or spaces around `=` that were not touched (in the chapter, `tax = 0.2` survived every lint fix). The formatter
has no rules to choose; it rewrites the whole file into one style. If it runs **first** and `ruff check --fix` runs
**second**, the fixes leave the file in a state the formatter would still change, so `ruff format --check` in CI
(or in the hook) fails even though "the formatter ran". The tool that touches the file last must be the
formatter: first `ruff check --fix`, then `ruff format`.

**Safe and unsafe.** A **safe** fix cannot change what the program does: removing an unused import (`F401`) or
trailing whitespace (`W291`). An **unsafe** fix **might** change behaviour, so `--fix` does not apply it. Example:
`p == None` to `p is None` (`E711`) is the same unless the type of `p` defines its own `==` (an array-like object
can compare equal to `None`), and `seen=[]` to `seen=None` plus `if seen is None: seen = []` (`B006`) changes
what every call does, on purpose, because the old code shared one list between all calls.

**Before `--unsafe-fixes`.** Do not turn it on blindly. First run `ruff check --fix --unsafe-fixes --diff` and read
every change (some findings have no fix at all and still need a human), apply the ones you agree with, run the tests,
and only then commit. Keep the two-command habit in the hook and in CI: `ruff check --fix`, then `ruff format`.

**Checklist: your answer should mention**
- [ ] ★ The formatter runs last: lint fixes can leave uneven layout, and `ruff format --check` passes only if the formatter touched the file last
- [ ] ★ A safe fix cannot change behaviour (unused import, trailing whitespace); an unsafe fix might, and is applied only with `--unsafe-fixes`
- [ ] An unsafe example with what could change: `== None` to `is None` (a type with its own `==`), or the mutable default `seen=[]` (behaviour of every call changes)
- [ ] Read `--diff` before accepting unsafe fixes, and run the tests afterwards
- [ ] The right order is `ruff check --fix` then `ruff format`

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
