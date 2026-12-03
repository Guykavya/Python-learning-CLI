# Trace: branches and merges

`TinyGit` is a cut-down version of the chapter's MiniGit (section 12), without files. A branch is a name for a
commit id; `head` is the name of the current branch; a commit moves the branch that `head` names (section 2.2). A
merge is a fast-forward when our commit is an ancestor of theirs, "already up to date" when theirs is an ancestor
of ours, and otherwise makes a merge commit whose **first** parent is ours (sections 3.3 to 3.6). `log()` lists
every commit reachable from HEAD, newest first; `log(first_parent=True)` follows only first parents.

```python
def ancestors(graph, tip):
    seen = set()
    stack = [tip]
    while stack:
        commit = stack.pop()
        if commit not in seen:
            seen.add(commit)
            stack.extend(graph[commit])
    return seen


class TinyGit:
    def __init__(self):
        self.parents = {}           # commit id -> list of parent ids
        self.messages = {}          # commit id -> message
        self.branches = {}          # branch name -> commit id
        self.head = "main"          # the name of the current branch
        self.count = 0

    def current(self):
        return self.branches.get(self.head)

    def _new(self, parents, message):
        self.count += 1
        cid = f"c{self.count}"
        self.parents[cid] = parents
        self.messages[cid] = message
        self.branches[self.head] = cid
        return cid

    def commit(self, message):
        parent = self.current()
        return self._new([parent] if parent else [], message)

    def branch(self, name):
        self.branches[name] = self.current()

    def checkout(self, name):
        self.head = name

    def merge(self, name):
        ours, theirs = self.current(), self.branches[name]
        if theirs in ancestors(self.parents, ours):
            return "Already up to date."
        if ours in ancestors(self.parents, theirs):
            self.branches[self.head] = theirs
            return "Fast-forward"
        self._new([ours, theirs], f"Merge {name}")
        return "Merge made"

    def log(self, first_parent=False):
        if first_parent:
            lines, cid = [], self.current()
            while cid:
                lines.append(f"{cid} {self.messages[cid]}")
                cid = self.parents[cid][0] if self.parents[cid] else None
            return lines
        reach = ancestors(self.parents, self.current())
        return [f"{cid} {self.messages[cid]}"
                for cid in sorted(reach, key=lambda c: int(c[1:]), reverse=True)]


repo = TinyGit()
repo.commit("start")
repo.commit("menu")
repo.branch("feature")
repo.checkout("feature")
repo.commit("form")
repo.commit("validate")
repo.checkout("main")
print(repo.merge("feature"))
repo.branch("fix")
repo.checkout("fix")
repo.commit("fix typo")
repo.checkout("main")
repo.commit("footer")
print(repo.merge("fix"))
print(repo.merge("feature"))
print("--- log")
print("\n".join(repo.log()))
print("--- first parent")
print("\n".join(repo.log(first_parent=True)))
print("--- branches")
for name in sorted(repo.branches):
    print(name, repo.branches[name])
```

Predict every line the program prints, **without running it**. Draw the graph on paper as you go: after each
command, write where `main`, `feature`, `fix` and `head` point.

**Example**: this shorter program

```python
repo = TinyGit()
repo.commit("one")
repo.branch("b")
repo.commit("two")
print(repo.merge("b"))
print("\n".join(repo.log()))
```

prints

```text
Already up to date.
c2 two
c1 one
```

(`b` stayed at `c1`, which is an ancestor of `main` at `c2`.) Write in `answer.txt` all the lines the big program
prints, in order (22 lines, including the three `---` lines).
