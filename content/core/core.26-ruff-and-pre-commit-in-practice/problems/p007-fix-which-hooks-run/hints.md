## Hint 1

Run the tests and read the first failure. Which input was it? Look at the three optional filters in the statement
one by one and ask, for each: does the broken function use it at all, and does it use it the right way? How is
`files` compared with the path now, and how should a regular expression be compared?

## Hint 2

```
def file_type(path): ...                      # .py python, .yaml/.yml yaml, .md markdown, else text

def accepts(hook, path):
    if hook has "files"   and not re.search(files, path): return False
    if hook has "exclude" and     re.search(exclude, path): return False
    if hook has "types"   and file_type(path) not in types: return False
    return True

ids = [hook["id"] for hook in hooks if any(accepts(hook, p) for p in changed_files)]
```
