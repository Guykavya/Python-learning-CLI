## Approach

A recursive function converts one hint. It carries one flag, `owned`, that says whether a `str` must be an
owned `String` (return values, and anything inside a list) or can be a borrowed `&str` (a parameter, directly or
inside an `Optional`). Peel `list[...]` and `Optional[...]` by slicing off the wrapper and recursing.

## Code

```python
def _convert(hint, owned):
    simple = {"int": "i64", "float": "f64", "bool": "bool"}
    if hint in simple:
        return simple[hint]
    if hint == "str":
        return "String" if owned else "&str"
    if hint.startswith("list[") and hint.endswith("]"):
        return "Vec<" + _convert(hint[5:-1], True) + ">"
    if hint.startswith("Optional[") and hint.endswith("]"):
        return "Option<" + _convert(hint[9:-1], owned) + ">"
    raise ValueError(f"unsupported hint: {hint}")


def pyo3_signature(name, hints, ret):
    params = ", ".join(f"{p}: {_convert(h, False)}" for p, h in hints)
    result = "()" if ret == "None" else _convert(ret, True)
    return f"fn {name}({params}) -> PyResult<{result}>"
```

## Complexity

O(n) in the length of the hint strings (one slice per nesting level).

## Another way

Use the `typing` module on real annotations (`typing.get_origin`, `get_args`) instead of strings: the structure is
already parsed, and you walk it the same way. Real tools (such as stub generators for PyO3) go the other direction,
from Rust types to a `.pyi` file, which is the `_core.pyi` of section 8.2.
