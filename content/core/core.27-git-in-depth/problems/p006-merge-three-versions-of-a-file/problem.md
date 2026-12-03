# Merge three versions of a file

Write `three_way_merge(base, ours, theirs)`, the merge of one file that git does in a merge (chapter sections 3.5,
4.1 and 4.5). The three arguments are **lists of lines** (strings without `"\n"`): the merge base, our version and
their version. Return a **tuple** `(merged_lines, conflict_count)`.

The rules, exactly as in the chapter:

1. Find each side's **edits** against the base: a region of base lines `base[start:end]` that the side replaced by
   some new lines (an insertion has `start == end`, a deletion has no new lines). `difflib.SequenceMatcher(None,
   base, other, autojunk=False).get_opcodes()` gives them: every opcode whose tag is not `"equal"`.
2. Put the edits of both sides together, sorted by `(start, end)`, and group them into **clusters**: an edit joins
   the current cluster when it **overlaps or touches** it, that is when `edit_start <= cluster_end`. Otherwise it
   starts a new cluster. (So two edits with at least one untouched base line between them are separate.)
3. Copy the base lines between clusters unchanged. For each cluster, build our text (the base region with only our
   edits applied) and their text (only their edits):
   - only one side has edits in the cluster: take that side's text;
   - both sides give the **same** text: take it once (no conflict);
   - otherwise it is a **conflict**: write the lines `"<<<<<<< ours"`, our text, `"======="`, their text,
     `">>>>>>> theirs"`, and count one conflict.

Do not change the three input lists.

**Example** (the chapter's `item.txt`)

```python
base   = ["title: Shop",        "price: 10", "colour: red", "size: M"]
ours   = ["title: Corner Shop", "price: 12", "colour: red", "size: M"]
theirs = ["title: Shop",        "price: 8",  "colour: red", "size: L"]
three_way_merge(base, ours, theirs)
# (["<<<<<<< ours", "title: Corner Shop", "price: 12", "=======", "title: Shop", "price: 8",
#   ">>>>>>> theirs", "colour: red", "size: L"], 1)
```

Our edit covers lines 1-2, their first edit covers line 2: they overlap, so the title is caught in the conflict.
Their second edit (`size`) is separated by the untouched `colour` line and goes through on its own.
