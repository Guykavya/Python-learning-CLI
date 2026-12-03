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
