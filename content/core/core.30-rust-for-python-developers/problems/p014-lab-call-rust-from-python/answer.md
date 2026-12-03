**The expected path**

```bash
uv init --lib --build-backend maturin speedy
cd speedy
# write src/lib.rs and src/speedy/__init__.py, save bench.py
uv sync
uv run python -c "import speedy; print(speedy.add(2, 3), speedy.count_primes(100))"
uv run python bench.py
```

**Step 1.** `pyproject.toml` (it names `maturin` as the build backend in `[build-system]`) and `Cargo.toml` (the Rust
crate, with `crate-type = ["cdylib"]` and the `pyo3` dependency) show that this is both a Python project and a Rust crate.

**Step 4.** The line must be `5 25`: two plus three, and 25 primes below 100.

**Step 5.** `speedy.add(2**63 - 1, 1)` raises `OverflowError: i64 overflow`: that message is **yours**, from
`checked_add` in `lib.rs`. `speedy.add("a", 1)` raises a `TypeError` that is produced by **PyO3's conversion** of the
argument, before your function runs.

**Step 6, what to record and how to judge it.** Write down the four `best=` times that **your** machine printed. Do not
copy anyone else's numbers: they depend on your processor and on the profile. Then compute two ratios, Python time
divided by Rust time, for `count_primes` and for the list sum. What you should see, in words:

- the two `count_primes` lines print the **same result**; if they do not, stop and find the bug before you read any time;
- the Rust `count_primes` is **clearly faster** than the pure Python loop (the chapter measured roughly an order of
  magnitude or more on its machine, with a release build; yours will differ, and a debug build will show a smaller gap);
- `sum_list` is **not** much faster than the built-in `sum`, and may well be **slower**, because the one million
  Python ints are first converted and copied into a Rust `Vec` before any adding happens.

**Step 7.** If `target/release` exists, you measured the release profile; if only `target/debug` exists, a debug
profile. Say which. A release build is the fair one for a speed claim.

**Step 8.** A loop-heavy function (like `fib` for a moderate `n` repeated many times inside Rust, or a prime test over
a large range) should show a gap like `count_primes`. A function called once with tiny input will show little or no
gain, because the fixed cost of the call dominates.

**The reasons (model sentences).** Rust won on `count_primes` because the whole loop runs as compiled machine code with
fixed-width integers, instead of one interpreted bytecode step at a time with Python objects. It won less, or lost, on
the list sum because the Python built-in `sum` is already C code, and the Rust version pays to copy a million elements
across the border first: the work saved was smaller than the cost of crossing.

**Self-check list.** You are done when all of these are true:

- [ ] `uv sync` finished and `import speedy` works inside `uv run`
- [ ] Step 4 printed `5 25`
- [ ] You can tell which of the two errors in step 5 came from your code and which from PyO3
- [ ] Both `count_primes` lines in `bench.py` printed the same result
- [ ] Your answer lists **your own** four times, the two ratios, and which profile you measured
- [ ] Your step-8 function has a pure Python twin, both timed, with a ratio and the same-result check
- [ ] You gave one reason for the big gap and one for the small (or negative) gap

**Checklist: your answer should mention**
- [ ] ★ Your own measured times (not copied) and the Python/Rust ratios, with the correctness check done first
- [ ] ★ A pure loop in Python is much slower than the same loop in Rust, because it runs as compiled code on fixed-width integers
- [ ] The list sum is not faster and may be slower: the whole list is converted and copied into a `Vec` at the border
- [ ] Which Cargo profile (release or debug) you measured, and that this changes the gap
- [ ] PyO3 raised the conversion errors (`TypeError`, `OverflowError` for too-large ints) and your code raised `i64 overflow`
- [ ] The function you added in step 8, with both times

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
