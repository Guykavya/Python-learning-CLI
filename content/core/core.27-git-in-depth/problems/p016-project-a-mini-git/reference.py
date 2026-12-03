import difflib


def ancestors(graph, tip):
    seen = set()
    stack = [tip]
    while stack:
        commit = stack.pop()
        if commit not in seen:
            seen.add(commit)
            stack.extend(graph[commit])
    return seen


def merge_bases(graph, a, b):
    common = ancestors(graph, a) & ancestors(graph, b)
    best = set(common)
    for commit in common:
        best -= ancestors(graph, commit) - {commit}
    return sorted(best)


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


class MiniGit:
    def __init__(self):
        self.commits = {}            # id -> {"parents": [...], "files": {...}, "message": str}
        self.branches = {}           # name -> commit id
        self.head = "main"           # a branch name, or a commit id when detached
        self.reflog = []             # (commit id, what happened), newest last
        self.counter = 0

    # --- pointers -------------------------------------------------------
    def current(self):
        return self.branches.get(self.head, self.head if self.head in self.commits else None)

    def graph(self):
        return {cid: list(c["parents"]) for cid, c in self.commits.items()}

    def _move_head(self, commit_id, why):
        if self.head in self.branches or self.head not in self.commits:
            self.branches[self.head] = commit_id      # move the branch HEAD names
        else:
            self.head = commit_id                     # detached: move HEAD itself
        self.reflog.append((commit_id, why))

    def _resolve(self, name):
        if name in self.branches:
            return self.branches[name]
        if name in self.commits:
            return name
        raise ValueError(f"unknown branch or commit {name!r}")

    # --- making commits -------------------------------------------------
    def _new_commit(self, parents, files, message):
        self.counter += 1
        cid = f"c{self.counter}"
        self.commits[cid] = {"parents": parents, "files": dict(files), "message": message}
        return cid

    def commit(self, message, changes):
        parent = self.current()
        files = dict(self.commits[parent]["files"]) if parent else {}
        files.update(changes)
        cid = self._new_commit([parent] if parent else [], files, message)
        self._move_head(cid, f"commit: {message}")
        return cid

    def branch(self, name):
        if self.current() is None:
            raise ValueError("cannot create a branch in an empty repository")
        if name in self.branches:
            raise ValueError(f"branch {name!r} already exists")
        self.branches[name] = self.current()

    def checkout(self, name):
        self._resolve(name)
        self.head = name
        self.reflog.append((self.current(), f"checkout: moving to {name}"))

    def reset_hard(self, target):
        target = self._resolve(target)
        self._move_head(target, f"reset: moving to {target}")

    # --- merging ----------------------------------------------------------
    def merge(self, name):
        if name not in self.branches:
            raise ValueError(f"unknown branch {name!r}")
        ours, theirs = self.current(), self.branches[name]
        graph = self.graph()
        if theirs in ancestors(graph, ours):
            return "Already up to date."
        if ours in ancestors(graph, theirs):
            self._move_head(theirs, f"merge {name}: Fast-forward")
            return "Fast-forward"
        base = merge_bases(graph, ours, theirs)[0]
        files, conflicted = {}, []
        b, o, t = (self.commits[c]["files"] for c in (base, ours, theirs))
        for path in sorted(set(b) | set(o) | set(t)):
            lines, count = three_way_merge(b.get(path, "").splitlines(),
                                           o.get(path, "").splitlines(),
                                           t.get(path, "").splitlines())
            files[path] = "\n".join(lines)
            if count:
                conflicted.append(path)
        if conflicted:
            return f"CONFLICT in {', '.join(conflicted)}: fix them, then commit"
        cid = self._new_commit([ours, theirs], files, f"Merge branch '{name}'")
        self._move_head(cid, f"merge {name}: Merge made by three-way merge")
        return "Merge made by three-way merge"

    # --- looking ------------------------------------------------------------
    def log(self):
        if self.current() is None:
            return []
        reach = ancestors(self.graph(), self.current())
        return [f"{cid} {self.commits[cid]['message']}"
                for cid in sorted(reach, key=lambda c: int(c[1:]), reverse=True)]
