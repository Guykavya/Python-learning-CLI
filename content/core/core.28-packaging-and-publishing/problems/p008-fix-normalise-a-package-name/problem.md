# Fix: normalise a package name

The index treats `Foo_Bar`, `foo.bar` and `FOO--bar` as the **same** project (chapter section 3.3, PEP 503). The
normalised form is **lower case**, with every **run** of the separators `-`, `_` and `.` replaced by **one hyphen**.
Nothing else changes (leading and trailing separators are not removed).

The function below is **wrong**. It has three bugs. Find them with the tests and fix them.

```python
import re


def normalize_name(name):
    return re.sub(r"[-_]", "-", name)
```

**Example**

```python
normalize_name("Foo_Bar")       # 'foo-bar'
normalize_name("FOO--bar")      # 'foo-bar'
normalize_name("foo-_.bar")     # 'foo-bar'
normalize_name("ruamel.yaml")   # 'ruamel-yaml'
```
