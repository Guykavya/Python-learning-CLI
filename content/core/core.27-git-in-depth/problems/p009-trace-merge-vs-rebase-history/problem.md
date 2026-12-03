# Trace: merge vs rebase history

The same work, integrated twice: once with a **merge**, once with a **rebase** followed by a fast-forward (chapter
sections 3.5, 3.6, 5.1 and 5.4). Both runs start from the same graph:

```text
A <- B <- C <- D      (feature)
      \
       `- E           (main)
```

A rebased copy of a commit gets a new id; here the copy of `X` is called `X'`. `show` prints the graph **newest
first** (the reverse of the dict's order, which is the order the commits were made), with the branches that point at
each commit, then the first-parent line of `main` and the number of commits reachable from `main`.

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


def first_parents(graph, tip):
    line = []
    while True:
        line.append(tip)
        if not graph[tip]:
            return line
        tip = graph[tip][0]


def start():
    graph = {"A": [], "B": ["A"], "C": ["B"], "D": ["C"], "E": ["B"]}
    refs = {"main": "E", "feature": "D"}
    return graph, refs


def show(title, graph, refs):
    print(f"== {title}")
    for commit in reversed(list(graph)):
        parents = ", ".join(graph[commit]) or "-"
        names = [name for name in sorted(refs) if refs[name] == commit]
        label = f"  ({', '.join(names)})" if names else ""
        print(f"{commit:3s} <- {parents}{label}")
    print("first parents of main:", " ".join(first_parents(graph, refs["main"])))
    print("commits on main:", len(ancestors(graph, refs["main"])))


# Run 1: merge feature into main
graph, refs = start()
graph["M"] = [refs["main"], refs["feature"]]
refs["main"] = "M"
show("merge", graph, refs)

# Run 2: rebase feature onto main, then fast-forward main
graph, refs = start()
replay = []
commit = refs["feature"]
while commit not in ancestors(graph, refs["main"]):
    replay.append(commit)
    commit = graph[commit][0]
new_tip = refs["main"]
for commit in reversed(replay):
    copy = commit + "'"
    graph[copy] = [new_tip]
    new_tip = copy
refs["feature"] = new_tip
refs["main"] = new_tip
show("rebase", graph, refs)
print("old D still on main?", "D" in ancestors(graph, refs["main"]))
```

Predict every line the program prints, **without running it**.

**Example**: if the program only called `show("start", *start())`, it would print

```text
== start
E   <- B  (main)
D   <- C  (feature)
C   <- B
B   <- A
A   <- -
first parents of main: E B A
commits on main: 3
```

Write in `answer.txt` all the lines the full program prints, in order (20 lines).
