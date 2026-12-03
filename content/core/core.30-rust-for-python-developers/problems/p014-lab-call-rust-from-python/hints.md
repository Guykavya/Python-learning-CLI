## Hint 1

Do the steps in order and read each command's output before the next one. If the build fails, read the first
`error` line of cargo's output: it usually names a missing tool (Rust not installed) or a typo in `lib.rs`. For the
timing question: where does the work happen in `count_primes` (inside Python or inside Rust), and what has to
happen to a list of a million numbers before Rust can add them?

## Hint 2

```
uv init --lib --build-backend maturin speedy ; cd speedy
(write src/lib.rs and src/speedy/__init__.py)
uv sync                                  # first build: slow, it downloads and compiles PyO3
uv run python -c "import speedy; print(speedy.add(2, 3), speedy.count_primes(100))"      # 5 25
uv run python bench.py                   # same result on both count_primes lines first, then compare times
ls target                                # release or debug?
```

If the extension does not reload after you edit `lib.rs`, run `uv sync` again: uv rebuilds when a `.rs` file changes.
