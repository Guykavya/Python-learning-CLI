## Hint 1

Split the job in three small functions. `changes(base, other)` turns the opcodes into `(start, end, new_lines)`
tuples. `apply(base, lo, hi, edits)` rebuilds `base[lo:hi]` with some edits applied (copy the base between the
edits, then the new lines of each edit). The main function only sorts, groups and decides. To group, keep for each
cluster its `lo`, its `hi` (the largest `end` so far) and its list of edits, each edit tagged `"ours"` or
`"theirs"`.

## Hint 2

```
edits = sorted(our edits tagged "ours" + their edits tagged "theirs", by (start, end))
clusters = []
for edit in edits:
    if clusters and edit.start <= clusters[-1].hi:  add it to the last cluster, hi = max(hi, edit.end)
    else:                                           start a new cluster {lo: start, hi: end, edits: [edit]}
merged, pos, count = [], 0, 0
for each cluster:
    merged += base[pos:lo]
    ours_text = apply(base, lo, hi, our edits of the cluster); theirs_text = same with theirs
    if no their edits or ours_text == theirs_text: merged += ours_text
    elif no our edits:                             merged += theirs_text
    else: count += 1; merged += ["<<<<<<< ours"] + ours_text + ["======="] + theirs_text + [">>>>>>> theirs"]
    pos = hi
return merged + base[pos:], count
```
