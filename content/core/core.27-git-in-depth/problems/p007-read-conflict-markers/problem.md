# Read conflict markers

After a conflicted merge the file holds **conflict blocks** (chapter sections 4.1 and 4.3):

```text
<<<<<<< HEAD
title: Corner Shop
price: 12
=======
title: Shop
price: 8
>>>>>>> sale
colour: red
size: L
```

A block starts with a line that **starts with** `<<<<<<<`; our lines follow until a line that is exactly
`=======`; their lines follow until a line that starts with `>>>>>>>`. Whatever comes after the seven characters
(`HEAD`, `sale`, `ours`, a commit id) is only a label. With the **diff3** style a block has a third part: after our
lines, a line starting with `|||||||` and then the **base** lines, up to `=======`. The base lines belong to neither
side.

Write two functions:

1. `parse_conflicts(text)` returns the list of blocks in the order they appear, each as a tuple
   `(ours_lines, theirs_lines)` of two lists of strings (lines without `"\n"`). Base lines of a diff3 block are left out.
2. `resolve(text, side)` returns the text with **every** block replaced, where `side` is
   - `"ours"`: keep only our lines,
   - `"theirs"`: keep only their lines,
   - `"both"`: our lines, then their lines.

   Lines outside the blocks stay as they are. Join the result with `"\n"`, and end it with `"\n"` exactly when
   `text` did.

Errors, both `ValueError`: a block that is not closed (the text ends inside it, or a block has no `=======`), and a
`side` that is not one of the three words.

**Example**

```python
text = "a\n<<<<<<< HEAD\nX\n=======\nY\n>>>>>>> topic\nb\n"
parse_conflicts(text)        # [(["X"], ["Y"])]
resolve(text, "theirs")      # "a\nY\nb\n"
resolve(text, "both")        # "a\nX\nY\nb\n"
```
