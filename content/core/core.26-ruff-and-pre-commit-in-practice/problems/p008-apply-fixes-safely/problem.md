# Apply fixes safely

A linter's `--fix` works by collecting **edits**: "replace the characters from `start` up to (not including) `end`
with this text" (chapter section 5). All the offsets refer to the **original** text. If you apply the edits one by
one from the front, the first edit moves everything behind it and the later offsets are wrong. A safe applier must
cope with that, and must refuse edits that fight over the same characters.

Write `apply_edits(source, edits)`. `edits` is a list of tuples `(start, end, text)`, in any order.

- Each edit replaces `source[start:end]` by `text`. An insertion has `start == end`; a deletion has `text == ""`.
- All offsets are **character offsets in the original `source`**. The result must be as if all edits were applied at once.
- Two edits **overlap** when, after sorting by `(start, end)`, an edit starts **before** the end of the previous one
  (`start < previous_end`). An edit that starts exactly where the previous one ends does **not** overlap. Overlap
  raises `ValueError`.
- An invalid edit (`start < 0`, `start > end`, or `end > len(source)`) also raises `ValueError`.
- Two insertions at the same offset are both applied, in the order they were given.
- It is a pure function: it never changes `source` or the `edits` list, and when it raises, nothing was applied.
- No edits: return `source` unchanged.

**Example**

```python
apply_edits("abcdef", [(1, 3, "X"), (4, 6, "YZ")])    # "aXdYZ"
apply_edits("abcdef", [(2, 5, "X"), (4, 6, "Y")])     # raises ValueError (overlap)
```

(The first call replaces `"bc"` by `"X"` and `"ef"` by `"YZ"`, so `"a"` and `"d"` stay. In the second call both edits want the `"e"` at offset 4, so they overlap.)
