# Fixed-size integers

A Python `int` never overflows. A Rust integer has a fixed width (chapter section 3.2), so `250 + 10` in a
`u8` needs a decision. Rust gives you explicit choices; two of them are:

- `wrapping_add`: wrap around like a clock (`250 + 10` is `4` in a `u8`);
- `checked_add`: give `None` when the true sum does not fit (otherwise `Some(sum)`; in Python we return the
  plain number, or `None`).

Copy `starter.py` to `solution.py` and write three functions. `type_name` is one of `"i8"`, `"i16"`, `"i32"`,
`"i64"`, `"u8"`, `"u16"`, `"u32"`, `"u64"`.

```python
int_range(type_name)                 # -> (lowest, highest)
wrapping_add(a, b, type_name)        # -> the sum wrapped into the range
checked_add(a, b, type_name)         # -> the sum, or None when it is out of range
```

- `int_range("u8")` is `(0, 255)`; `int_range("i8")` is `(-128, 127)`.
- Any other `type_name` (`"usize"`, `"f32"`, `"int"`) raises `ValueError`.
- `a` and `b` are always **in range** for the type; only their sum may be out of range.
- A wrapped sum is the one value in the range that is equal to the true sum **modulo the size of the
  range** (256 for 8 bits).

**Example**

```python
int_range("i8")                # (-128, 127)
wrapping_add(250, 10, "u8")    # 4
checked_add(250, 5, "u8")      # 255
checked_add(250, 10, "u8")     # None
```
