## Hint 1

`hashlib.sha256` does not take a text, it takes **bytes**: which method turns a text into bytes, and which encoding does
the statement ask for? The object it gives has a method that returns the digest as a hexadecimal text. How do you keep
only the first twelve characters, and how do you glue the four parts with hyphens?

## Hint 2

```
digest = hashlib.sha256(lock_text.encode("utf-8")).hexdigest()[:12]
return f"uv-{os_name}-{python}-{digest}"
```
