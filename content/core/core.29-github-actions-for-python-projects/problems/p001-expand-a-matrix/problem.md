# Expand a matrix

A `strategy: matrix:` block makes one job per **combination** of its axes (chapter section 3.1). Workflows are plain
Python dictionaries here (the shape YAML turns into), so a matrix is a dict of lists, and `include` and `exclude` are
lists of dicts. Write

```python
expand_matrix(matrix, include=(), exclude=())
```

It returns the list of job combinations, each a new dict. The exact rule:

1. **Product.** Take the axes in the order of the dict `matrix` (first axis = outermost). The combinations are the
   cartesian product, in **product order**: the last axis changes fastest. Each combination is a dict with one key per
   axis.
2. **Exclude.** Remove every combination that matches **any** `exclude` entry. An entry matches a combination when
   **all the keys of the entry** have the same value in the combination. Fewer keys in the entry means more matches.
3. **Include**, one entry after another, in the order given. For one entry, look at the combinations that are left.
   An entry matches a combination when every key of the entry **that is an axis name** has the same value in that
   combination (keys that are not axes are extra data and are ignored in the comparison).
   - If the entry matches one or more combinations, **add all its keys** to each of them (`combo.update(entry)`).
   - If it matches **none**, append a new combination, a copy of the entry, at the **end** of the list.

So the final order is: the product order of the surviving combinations, then the appended includes, in the order of
the `include` list. `exclude` is applied **before** `include`: an include may bring back a combination that was excluded
(it then counts as "matches none" and is appended).

Do not change the arguments: the caller's dicts and lists must stay as they were. (This is a model of GitHub's rules as
the chapter describes them. The real expansion is only confirmed by a real run, lab problem p012.)

**Example**

```python
matrix = {"os": ["ubuntu-latest", "windows-latest"], "python": ["3.11", "3.12", "3.13"]}
exclude = [{"os": "windows-latest", "python": "3.11"}]
include = [{"os": "ubuntu-latest", "python": "3.14"}]
combos = expand_matrix(matrix, include, exclude)
len(combos)    # 6   (6 in the product, 1 excluded, 1 appended)
combos[0]      # {'os': 'ubuntu-latest', 'python': '3.11'}
combos[-1]     # {'os': 'ubuntu-latest', 'python': '3.14'}

expand_matrix({"python": ["3.11", "3.12"]}, include=[{"python": "3.11", "experimental": True}])
# [{'python': '3.11', 'experimental': True}, {'python': '3.12'}]
```
