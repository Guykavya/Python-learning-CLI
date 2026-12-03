## Hint 1

The hints can nest, so which technique handles "a thing that contains a smaller thing of the same kind"?
What must you know to choose between `&str` and `String`: only the hint text, or also where it appears?
How do you peel `list[...]` or `Optional[...]` off a string so that you can convert what is inside?

## Hint 2

```
def convert(hint, owned):                # owned = True for return values and for items inside a list
    if hint == "int":   return "i64"      # float -> f64, bool -> bool
    if hint == "str":   return "String" if owned else "&str"
    if hint starts with "list[" and ends with "]":      return "Vec<" + convert(inside, True) + ">"
    if hint starts with "Optional[" and ends with "]":  return "Option<" + convert(inside, owned) + ">"
    raise ValueError(...)  # name the hint
params = ", ".join(f"{p}: {convert(h, False)}" for ...)
ret    = "()" if ret == "None" else convert(ret, True)
return f"fn {name}({params}) -> PyResult<{ret}>"
```
