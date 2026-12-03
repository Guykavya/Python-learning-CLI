# Python hints to a PyO3 signature

When you expose a Rust function to Python with PyO3 (chapter section 8.4), the Python type hints map
mechanically to Rust types:

| Python hint | Rust parameter type | Rust return type |
|---|---|---|
| `int` | `i64` | `i64` |
| `float` | `f64` | `f64` |
| `bool` | `bool` | `bool` |
| `str` | `&str` (borrowed text in) | `String` (owned text out) |
| `list[T]` | `Vec<T'>` | `Vec<T'>` |
| `Optional[T]` | `Option<T'>` | `Option<T'>` |

(`T'` is the Rust type of `T`.) Two extra rules:

- A `str` **inside a list** is always `String`, even in a parameter: the list is **copied** into a Rust vector,
  so its items are owned. `list[str]` is `Vec<String>`. A `str` directly in a parameter, or in an `Optional`
  in a parameter, is `&str`: `Optional[str]` as a parameter is `Option<&str>`.
- Every return value is wrapped in `PyResult<...>`. The return hint `"None"` becomes `PyResult<()>`.

Copy `starter.py` to `solution.py` and write `pyo3_signature(name, hints, ret)`:

- `name` is the function name;
- `hints` is a list of `(param_name, hint_string)` pairs;
- `ret` is a hint string, or `"None"`.

It returns the signature as one string in exactly this layout:

```text
fn NAME(p1: T1, p2: T2) -> PyResult<R>
```

With no parameters: `fn NAME() -> PyResult<R>`.

A hint string that is not in the table (for example `"dict"`, `"bytes"`, `"list[dict]"`) raises
`ValueError`; the message must contain the unknown name. `"None"` is allowed only as `ret`, not as a parameter.
Hints can nest: `Optional[list[int]]`, `list[Optional[str]]`.

**Example**

```python
pyo3_signature("count_primes", [("limit", "int")], "int")
# 'fn count_primes(limit: i64) -> PyResult<i64>'

pyo3_signature("shout", [("text", "str")], "str")
# 'fn shout(text: &str) -> PyResult<String>'
```
