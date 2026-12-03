import difflib


def changes(base, other):
    """The edits that turn base into other, as (start, end, new_lines) in base positions."""
    matcher = difflib.SequenceMatcher(None, base, other, autojunk=False)
    return [(i1, i2, other[j1:j2])
            for tag, i1, i2, j1, j2 in matcher.get_opcodes() if tag != "equal"]


def apply(base, lo, hi, edits):
    """base[lo:hi] with the edits (all inside lo..hi) applied."""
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
        if clusters and edit[0] <= clusters[-1]["hi"]:      # overlaps or touches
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
            merged += ours_text                   # only we changed it, or the same change
        elif not mine:
            merged += theirs_text                 # only they changed it
        else:
            conflicts += 1
            merged += ["<<<<<<< ours"] + ours_text + ["======="] + theirs_text + [">>>>>>> theirs"]
        pos = hi
    return merged + base[pos:], conflicts
