# Which paths escape?

Chapter section 2.1. This problem is the module's `trace` assessment. The function below is the chapter's `Sandbox.resolve`, written as a plain function, with a **one-word reason** in every `PathEscape`: `invalid`, `absolute`, `outside` or `trash`. Ten paths a model might send are tried against an empty folder `ws`.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. (The temporary folder's real location does not matter: only paths relative to the root are printed. The answer is the same on every operating system.)

```python
import tempfile
from pathlib import Path

TRASH = ".trash"


class PathEscape(Exception):
    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason            # one word: invalid / absolute / outside / trash


def resolve(root, rel):
    """The chapter's Sandbox.resolve (section 2.1), with a one-word reason in every PathEscape."""
    if not isinstance(rel, str) or "\x00" in rel:
        raise PathEscape("invalid")
    if rel.startswith(("/", "\\")) or (len(rel) > 1 and rel[1] == ":"):
        raise PathEscape("absolute")
    target = (root / rel).resolve()
    try:
        inner = target.relative_to(root)
    except ValueError:
        raise PathEscape("outside") from None
    if inner.parts and inner.parts[0] == TRASH:
        raise PathEscape("trash")
    return target


root = (Path(tempfile.mkdtemp()) / "ws").resolve()
root.mkdir()
paths = [
    "notes/ideas.txt",
    "./inbox/../notes/diary.txt",
    ".",
    "..",
    "notes/../../outside_secret.txt",
    "/etc/passwd",
    "C:\\Windows",
    "\\\\server\\share",
    "inbox/../.trash/manifest.jsonl",
    "notes/a\x00.txt",
]
for i, rel in enumerate(paths, start=1):
    try:
        print(f"{i}. ok {resolve(root, rel).relative_to(root).as_posix()}")
    except PathEscape as e:
        print(f"{i}. PathEscape {e.reason}")
```

Careful with the Python string literals: `"C:\\Windows"` is the 10-character text `C:\Windows`, `"\\\\server\\share"` is `\\server\share`, and `"notes/a\x00.txt"` contains a null byte.

## Example

Path 1 stays inside, so the line is `1. ok notes/ideas.txt` (the resolved path, made relative to the root again, with `/` separators).

## After you answer

Which of the ten would a check like `".." in rel` get wrong, in each direction (a safe path refused, a dangerous one allowed)?
