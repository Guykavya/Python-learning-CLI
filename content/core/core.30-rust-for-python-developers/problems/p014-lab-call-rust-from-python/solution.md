## Approach

Follow the chapter's section 8: the template creates the Python and Rust halves, you write the Rust function and a
two-line Python re-export, and `uv sync` builds and installs the extension. Then you do the part no one can do for
you: measure, **with the correctness check first**.

## Code

The commands are in the hints and the program text is in `problem.md`. A possible function for step 8:

```rust
#[pyfunction]
fn fib(n: u64) -> u64 {
    let (mut a, mut b) = (0u64, 1u64);
    for _ in 0..n {
        let next = a.wrapping_add(b);
        a = b;
        b = next;
    }
    a
}
```

```python
def fib_py(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
```

(They differ for large `n`: the Rust `u64` wraps around and Python's `int` does not, so compare only for small `n`,
such as 90 or less. This is the integer lesson of chapter section 3.2 again.)

## Complexity

Not applicable.

## Another way

Skip uv and run `maturin develop` inside a virtual environment, or `maturin build --release` to get a wheel file.
Under the hood `uv sync` does the same through the maturin build backend.
