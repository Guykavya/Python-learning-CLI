## Approach

The three bugs were: `files` was compared with `==` instead of searched as a regular expression; `exclude` was never
read; `types` was never read. Put the three tests in one helper `accepts(hook, path)`, and let a hook run when
`any` changed file is accepted. The three filters must be checked on the **same** file, not one filter per file.

## Code

```python
import re


def file_type(path):
    if path.endswith(".py"):
        return "python"
    if path.endswith((".yaml", ".yml")):
        return "yaml"
    if path.endswith(".md"):
        return "markdown"
    return "text"


def accepts(hook, path):
    if "files" in hook and not re.search(hook["files"], path):
        return False
    if "exclude" in hook and re.search(hook["exclude"], path):
        return False
    if "types" in hook and file_type(path) not in hook["types"]:
        return False
    return True


def hooks_to_run(hooks, changed_files):
    return [hook["id"] for hook in hooks if any(accepts(hook, path) for path in changed_files)]
```

## Complexity

O(h * f) regular-expression checks for `h` hooks and `f` changed files.

## Another way

Filter the files once per hook (`[p for p in changed_files if accepts(hook, p)]`) and run when the list is not empty.
That also gives you the exact list of files to pass to the hook, which is what pre-commit really does.
