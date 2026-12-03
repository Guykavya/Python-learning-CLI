## Hint 1

A wheel name is a list of fields glued with hyphens. After you cut off the `.whl`, which string method turns the rest
into a list? How many items may the list have, and what do the extra item and the optional key have in common?
For the other direction: why must a hyphen in the project name be replaced before you glue the fields?

## Hint 2

```
parse:
    if not filename.endswith(".whl"): raise ValueError
    parts = filename[:-4].split("-")
    if len(parts) not in (5, 6) or "" in parts: raise ValueError
    keys = ["name", "version", "python", "abi", "platform"]
    if len(parts) == 6: keys.insert(2, "build")
    return dict(zip(keys, parts))

make:
    fields = [name.replace("-", "_"), version] + ([build] if build else []) + [python, abi, platform]
    return "-".join(fields) + ".whl"
```
