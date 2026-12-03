## Hint 1

Run the tests and read the **first** failing message. Which input did it use, and what did the function
return? Think about the order of the `if` statements: when `pip install -r requirements.txt` arrives, which
branch catches it first?

## Hint 2

```
parts = command.split()
if parts starts with ["pip", "install"]:
    if the first option after it is "-r":   -> "uv pip install " + rest
    else:                                    -> "uv add " + rest
if parts starts with ["pip", "uninstall"]:   -> remove the word "-y" from the rest, then "uv remove " + rest
if parts starts with ["python", "-m", "venv"]:
    the folder name ".venv" (or nothing) -> "uv venv"; any other folder -> "uv venv " + folder
```

Compare **lists of words** (`parts[:2] == ["pip", "install"]`) instead of using `==` on the whole command
text for a rule that has arguments.
