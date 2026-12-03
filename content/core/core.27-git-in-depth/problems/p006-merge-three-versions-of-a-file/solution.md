## Approach

This is the merge of chapter section 4.5. Each side's diff against the base gives a list of edits in **base
positions**, so the two sides can be compared on the same ruler. Sorting all edits by their start and sweeping from
left to right groups those that overlap or touch into clusters (the `<=` makes touching edits join, which is why
neighbouring-line changes conflict, as git's do). A cluster is then decided by the table of section 3.5: one side
only, the same change on both, or a conflict.

## Code

```python
import difflib


def changes(base, other):
    matcher = difflib.SequenceMatcher(None, base, other, autojunk=False)
    return [(i1, i2, other[j1:j2])
            for tag, i1, i2, j1, j2 in matcher.get_opcodes() if tag != "equal"]


def apply(base, lo, hi, edits):
    result, pos = [], lo
    for start, end, new in edits:
        result += base[pos:start] + new
        pos = end
    return result + base[pos:hi]


def three_way_merge(base, ours, theirs):
    edits = sorted([(s, e, new, "ours") for s, e, new in changes(base, ours)] +
                   [(s, e, new, "theirs") for s, e, new in changes(base, theirs)],
                   key=lambda edit: (edit[0], edit[1]))
    clusters = []
    for edit in edits:
        if clusters and edit[0] <= clusters[-1]["hi"]:
            clusters[-1]["edits"].append(edit)
            clusters[-1]["hi"] = max(clusters[-1]["hi"], edit[1])
        else:
            clusters.append({"lo": edit[0], "hi": edit[1], "edits": [edit]})
    merged, pos, conflicts = [], 0, 0
    for cluster in clusters:
        lo, hi = cluster["lo"], cluster["hi"]
        merged += base[pos:lo]
        mine = [e[:3] for e in cluster["edits"] if e[3] == "ours"]
        yours = [e[:3] for e in cluster["edits"] if e[3] == "theirs"]
        ours_text, theirs_text = apply(base, lo, hi, mine), apply(base, lo, hi, yours)
        if not yours or ours_text == theirs_text:
            merged += ours_text
        elif not mine:
            merged += theirs_text
        else:
            conflicts += 1
            merged += ["<<<<<<< ours"] + ours_text + ["======="] + theirs_text + [">>>>>>> theirs"]
        pos = hi
    return merged + base[pos:], conflicts
```

## Complexity

The two diffs dominate: `SequenceMatcher` is roughly quadratic in the number of lines in the worst case, usually
much faster. Sorting and the sweep are O(k log k) for `k` edits.

## Another way

Compare line by line when all three lists have the same length (no insertions or deletions): for each index use the
five-row table of section 3.5 directly. It is a good first version, but it cannot handle added or removed lines, and
it does not make touching changes conflict, so it disagrees with git in the first row of the chapter's table.
