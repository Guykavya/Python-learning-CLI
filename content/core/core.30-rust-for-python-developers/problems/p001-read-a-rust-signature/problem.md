# Read a Rust signature

A Rust function declares the type of every parameter and of its result (chapter section 3.3):

```text
fn add(a: i32, b: i32) -> i32
fn greet(name: &str)
fn push_one(v: &mut Vec<i32>)
fn now() -> u64
```

Copy `starter.py` to `solution.py` and write `parse_signature(text)`. It reads one signature (a plain
Python string) and returns a tuple of three things:

1. the function **name** (a string);
2. a list of `(param, type)` pairs, in order (an empty list for no parameters);
3. the **return type** as a string, or `None` when the signature has no `->`.

Rules:

- Types are copied **as written**, only stripped of spaces: `&mut Vec<i32>` stays `&mut Vec<i32>`.
- No type contains a comma (so `HashMap<String, i32>` never appears). That means you may cut the
  parameter list at every comma.
- Return types contain no parentheses.
- The text may have extra spaces, and may end with a body in braces, `{ a + b }`. The body is not part of
  the signature, so it must not change the result.

**Example**

```python
parse_signature("fn add(a: i32, b: i32) -> i32")
# ('add', [('a', 'i32'), ('b', 'i32')], 'i32')

parse_signature("fn greet(name: &str)")
# ('greet', [('name', '&str')], None)
```
