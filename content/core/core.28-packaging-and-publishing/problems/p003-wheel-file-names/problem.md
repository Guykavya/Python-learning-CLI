# Wheel file names

A wheel's file name carries information (chapter section 5.2):

```text
{name}-{version}-{python}-{abi}-{platform}.whl           5 fields
{name}-{version}-{build}-{python}-{abi}-{platform}.whl   6 fields, with an optional build tag
greetkit-0.1.0-py3-none-any.whl
```

Write two functions.

**`parse_wheel_name(filename)`** returns a dict with the keys `name`, `version`, `python`, `abi`, `platform`, and
also `build` when (and only when) the name has six fields. The values are the text of the fields, unchanged.
It raises `ValueError` when

- the file name does not end in `.whl`,
- it does not have 5 or 6 fields (separated by `-`) before the `.whl`, or
- any field is empty.

**`make_wheel_name(name, version, python="py3", abi="none", platform="any", build=None)`** builds a wheel file
name. The hyphens of the **name** are replaced by underscores (a hyphen separates fields, so it cannot appear inside
one): `greet-kit` becomes `greet_kit`. Other characters (dots, underscores) stay as they are. When `build` is
given (a text such as `"1"`), it is written between the version and the python tag; with `build=None` the name has
five fields.

**Example**

```python
parse_wheel_name("greetkit-0.1.0-py3-none-any.whl")
# {'name': 'greetkit', 'version': '0.1.0', 'python': 'py3', 'abi': 'none', 'platform': 'any'}
make_wheel_name("greet-kit", "1.0")                 # 'greet_kit-1.0-py3-none-any.whl'
make_wheel_name("greet-kit", "1.0", build="2")      # 'greet_kit-1.0-2-py3-none-any.whl'
parse_wheel_name("greetkit-0.1.0.tar.gz")           # ValueError
```
