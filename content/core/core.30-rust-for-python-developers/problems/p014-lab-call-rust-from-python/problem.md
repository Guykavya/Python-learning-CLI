# Lab: call Rust from Python

**Goal.** Build a small Python package with a Rust core (PyO3 and maturin, via uv), call a Rust function from
Python, check that it gives the same answer as Python, and measure both on **your** machine.

This is a **lab**: it needs the real Rust toolchain and the internet (the first build downloads PyO3 and its
helper crates, which takes a minute or more). No automatic test can check it. Chapter section 8 walks through
the same steps with captured output; do this lab after reading it. Work in a **new folder outside this course**,
for example `~/speedylab`.

**Source.** After `uv init --lib --build-backend maturin speedy`, replace `src/lib.rs` with:

```rust
use pyo3::exceptions::PyOverflowError;
use pyo3::prelude::*;

#[pymodule]
mod _core {
    use super::*;

    /// Add two numbers, failing instead of wrapping around.
    #[pyfunction]
    fn add(a: i64, b: i64) -> PyResult<i64> {
        a.checked_add(b)
            .ok_or_else(|| PyOverflowError::new_err("i64 overflow"))
    }

    /// Sum a list of integers.
    #[pyfunction]
    fn sum_list(values: Vec<i64>) -> i64 {
        values.iter().sum()
    }

    /// Count primes below `limit` by trial division.
    #[pyfunction]
    fn count_primes(limit: u64) -> u64 {
        let mut count = 0;
        for n in 2..limit {
            let mut is_prime = true;
            let mut d = 2;
            while d * d <= n {
                if n % d == 0 {
                    is_prime = false;
                    break;
                }
                d += 1;
            }
            if is_prime {
                count += 1;
            }
        }
        count
    }
}
```

and `src/speedy/__init__.py` with

```python
from speedy._core import add, count_primes, sum_list

__all__ = ["add", "count_primes", "sum_list"]
```

The timing script, `bench.py`, in the project folder:

```python
import time

import speedy


def count_primes_py(limit):
    count = 0
    for n in range(2, limit):
        is_prime = True
        d = 2
        while d * d <= n:
            if n % d == 0:
                is_prime = False
                break
            d += 1
        if is_prime:
            count += 1
    return count


def best_of(fn, *args, repeat=3):
    best = None
    for _ in range(repeat):
        start = time.perf_counter()
        result = fn(*args)
        elapsed = time.perf_counter() - start
        best = elapsed if best is None else min(best, elapsed)
    return result, best


data = list(range(1_000_000))
for label, fn, arg in [
    ("count_primes python", count_primes_py, 200_000),
    ("count_primes rust  ", speedy.count_primes, 200_000),
    ("sum built-in       ", sum, data),
    ("sum_list rust      ", speedy.sum_list, data),
]:
    result, seconds = best_of(fn, arg)
    print(f"{label} result={result} best={seconds * 1000:.1f} ms")
```

**Task.**

1. Create the project: `uv init --lib --build-backend maturin speedy`, `cd speedy`. List the files. Which two files
   say that this is both a Python project and a Rust crate?
2. Write the `lib.rs` and `__init__.py` above. (The template may use a different PyO3 version than the chapter:
   keep the `Cargo.toml` that **your** uv generated.)
3. `uv sync`. It compiles the Rust code. Note how long the first build took.
4. Check correctness first: `uv run python -c "import speedy; print(speedy.add(2, 3), speedy.count_primes(100))"`.
5. Trigger the error paths with `speedy.add(2**63 - 1, 1)` and `speedy.add("a", 1)`. Which error comes from your Rust
   code and which from PyO3's conversion?
6. Save `bench.py` and run `uv run python bench.py`. Check that the two `count_primes` lines print the **same** result before you
   trust any time.
7. Find out which Cargo profile was built: look in `target/` for `release` or `debug`. (Optional: add
   `profile = "dev"` under `[tool.maturin]` in `pyproject.toml`, run `uv sync` again, and re-measure.)
8. Add **one function of your own** to `lib.rs` (for example `fn fib(n: u64) -> u64` with a loop, or `fn is_palindrome(s: &str) -> bool`),
   expose it with `#[pyfunction]`, rebuild with `uv sync`, write its pure Python twin, and time both.

**What to write in `answer.md`.** (1) The output of step 4, (2) which profile you measured, (3) **your own** four
times from step 6 and the two ratios (Python time divided by Rust time), (4) the function you added in step 8, its
two times and ratio, and (5) in two or three sentences, **one reason** for each gap you saw: why Rust won
where it did, and why it won less (or lost) on the list sum.
