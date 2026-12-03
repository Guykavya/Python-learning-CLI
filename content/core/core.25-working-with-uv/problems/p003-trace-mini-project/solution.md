## Approach

Follow the three tables line by line. The only methods that write `locked` are `lock()` (and, through it,
`add` and `remove`); the only method that writes `installed` is `sync()`.

```text
1 [('requests', 5)]                   add: wanted {requests: 2}; lock picks newest 5; sync installs it
(NEWEST changes to 6: nothing is re-locked)
2 [('requests', 5), ('six', 3)]       add six: requests keeps 5 because 5 >= 2; six is new -> 3
(hand edit: wanted requests = 6, no lock)
3 [('requests', 5), ('six', 3)]       sync() only copies locked to installed, so nothing changes
4 5 6                                 locked 5, wanted 6: the three tables disagree
5 6 5                                 lock(): 5 >= 6 is False -> NEWEST 6; installed is still 5
6 [('requests', 6), ('six', 3)]       sync() now installs the lock
7 [('requests', 6)]                   remove six: wanted, locked and installed all lose it
8 {} {} {}                            everything removed
```

## Code

Nothing to write for a trace. Run the program afterwards to check yourself.

## Complexity

Not applicable. Each method loops once over the packages.

## Another way

Map each line to the real command: `add` is `uv add`, `lock` is `uv lock`, `sync` is `uv sync`. Line 3
is what `uv sync --frozen` does when you edited `pyproject.toml` but not the lock: the edit is ignored.
Line 5 is the lock catching up with your edit, and line 6 is the sync that applies it. The real uv does
those two steps for you when you use `uv run` or plain `uv sync`; `--locked` would have stopped at line 3
with an error instead.
