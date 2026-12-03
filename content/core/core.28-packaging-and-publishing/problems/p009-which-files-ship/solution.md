## Approach

One helper answers "does this path match this pattern?", with a special case for patterns that end in `/`. The main
function keeps the paths for which some include pattern matches and no exclude pattern matches, then sorts them.

## Code

```python
from fnmatch import fnmatchcase


def matches(path, pattern):
    if pattern.endswith("/"):
        return path.startswith(pattern)
    return fnmatchcase(path, pattern)


def select_files(files, include, exclude):
    chosen = []
    for path in files:
        if any(matches(path, p) for p in include) and not any(matches(path, p) for p in exclude):
            chosen.append(path)
    return sorted(chosen)
```

## Complexity

O(f x p) pattern checks for `f` files and `p` patterns, plus O(f log f) for the sort.

## Another way

Compile each pattern once (`fnmatch.translate` gives a regular expression) so a long file list does not repeat the
translation work. Real backends add rules for **path-aware** globs, where `*` stops at `/` and `**` crosses folders.
That is why, after any change to the layout, you list the real archive and read it (section 5.4).
