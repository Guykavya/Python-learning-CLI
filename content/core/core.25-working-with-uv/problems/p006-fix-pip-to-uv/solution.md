## Approach

Split the command into words, and match the first words with list slices. Handle the special case (`-r`)
before the general one (`install`), drop `-y`, and let the venv rule match when a folder name follows.

## Code

```python
def pip_to_uv(command):
    parts = command.split()
    if parts[:2] == ["pip", "install"]:
        rest = parts[2:]
        if rest[:1] == ["-r"]:
            return "uv pip install " + " ".join(rest)
        return "uv add " + " ".join(rest)
    if parts[:2] == ["pip", "uninstall"]:
        rest = [word for word in parts[2:] if word != "-y"]
        return "uv remove " + " ".join(rest)
    if parts == ["pip", "freeze"]:
        return "uv pip freeze"
    if parts[:3] == ["python", "-m", "venv"]:
        rest = parts[3:]
        if rest in ([], [".venv"]):
            return "uv venv"
        return "uv venv " + " ".join(rest)
    return None
```

The three bugs in the starter were: (1) the `-r` rule was written **after** the general `pip install`
rule, so it was never reached and `-r requirements.txt` became `uv add -r requirements.txt`;
(2) `pip uninstall -y x` kept the `-y`, which `uv remove` does not accept; (3) the venv rule compared the
whole command with `==` to `"python -m venv"`, so it never matched a command that names a folder.

## Complexity

O(n) in the number of words of the command.

## Another way

A table of `(prefix, handler)` pairs checked in order makes the order explicit and easy to extend. For a
real tool, write the rules as data and test each row, as the tests here do.
