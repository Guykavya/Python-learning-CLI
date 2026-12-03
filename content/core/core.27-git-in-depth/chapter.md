# Chapter 27: Git in depth

You have used git since chapter 1, and swe.01 walked through the daily workflow: commit, branch, merge, rebase, stash, undo, pull requests. You can follow the recipes. This chapter is about the **model underneath the recipes**, so that you can **predict** what a command will do before you run it, and get back out when something surprises you.

The whole chapter rests on one picture: **git is a graph of commits, plus a few named pointers into it.** Every command you know either adds nodes to the graph or moves a pointer. Once you see commands that way, merge, rebase, reset, the reflog and bisect stop being magic words and become small, predictable moves. In the last section you write a mini git in Python that does those moves on an in-memory graph.

By the end of this chapter you reach three outcomes:

- You can **predict what a merge, rebase or reset does to the commit graph**.
- You can **resolve a conflict and recover a deleted branch with the reflog**.
- You can **find the commit that broke something with bisect**.

Along the way you will answer these questions:

- What exactly is a commit, and why does changing one letter of an old commit change every commit after it?
- Why is creating a branch instant, even in a huge project?
- When does git fast-forward, and when does it make a merge commit? What is a merge base?
- Why do two edits on **neighbouring** lines conflict, when the same edits a few lines apart merge cleanly?
- What does rebase really do to your commits, and why is rebasing shared history dangerous?
- What are `reset --soft`, `--mixed` and `--hard`, and which one can lose work?
- Where does a "deleted" commit go, and how long can you get it back?
- How can 4 test runs find the bad commit among 15 candidates?
- Why can `git push --force-with-lease` still delete a colleague's work?

Prerequisites: core.01 section 7 (git basics: the three areas, commits, branches) and core.14 (sets and dicts, which model the graph here). swe.01 sections 2 to 10 are the workflow companion of this chapter: this chapter does not repeat its step-by-step recipes and links to them instead.

## How to use this chapter

- Practise in a **scratch folder**, never inside a project you care about. Several commands here **rewrite history or delete work** on purpose (`reset --hard`, `rebase`, `branch -D`, forced pushes).
- **Every git output below was captured by really running git 2.53** in scratch repositories, with a made-up identity (`Practice User <practice@example.com>`). To make the runs repeatable, every commit was given a fixed date. **Machine-specific values** are labelled: commit hashes (they depend on the name, e-mail, date and content, so yours will differ), dates, and paths (shown as `/home/you/gitlab/...`).
- Git prints some progress lines (`Rebasing (1/2)`) and then overwrites them on the same terminal line. The outputs below show what stays on the screen.
- The `python run` blocks are real Python that model git on a dictionary graph, run by the chapter tools like in every other chapter. Several of them recompute a result that git printed, and check that the two agree.
- The tests of this module's problems also model git in pure Python. They never run git. The real tool appears here and in two lab problems.
- Where a block says "Predict the output", decide first, then open the hidden answer.

## Table of contents

1. [The graph model: objects, commits and parents](#1-the-graph-model-objects-commits-and-parents)
2. [Branches and HEAD are pointers](#2-branches-and-head-are-pointers)
3. [Fast-forward and three-way merge](#3-fast-forward-and-three-way-merge)
4. [Conflicts and markers](#4-conflicts-and-markers)
5. [Rebase versus merge](#5-rebase-versus-merge)
6. [Interactive rebase and squash](#6-interactive-rebase-and-squash)
7. [reset, revert and the reflog](#7-reset-revert-and-the-reflog)
8. [stash and cherry-pick](#8-stash-and-cherry-pick)
9. [bisect](#9-bisect)
10. [Pushing, pull requests and clean history](#10-pushing-pull-requests-and-clean-history)
11. [Common traps](#11-common-traps)
12. [Project: a mini Git](#12-project-a-mini-git)
13. [Summary](#summary)

## 1. The graph model: objects, commits and parents

### 1.1 Git is a store of objects

Inside every repository is a folder `.git`. Most of what git knows lives in `.git/objects`: a store of **objects**, each saved under a name that is computed from its content. Make a tiny repository and look:

```bash
git init
```

```text
Initialized empty Git repository in /home/you/gitlab/objects/.git/
```

```bash
printf 'hello\n' > hello.txt
git hash-object hello.txt
```

```text
ce013625030ba8dba906f756967f9e9ca394464a
```

`git hash-object` prints the **object id** that this content would get: a 40-digit hexadecimal **SHA-1** hash. Stage the file, and the object appears in the store, in a folder named after its first two digits:

```bash
git add hello.txt
find .git/objects -type f | sort
```

```text
.git/objects/ce/013625030ba8dba906f756967f9e9ca394464a
```

Nothing has been committed yet, but the file's content is already saved. That object is a **blob** (binary large object): just the bytes of the file, without its name.

### 1.2 The id is the content

Where does that id come from? Git puts a short header in front of the content (`blob`, a space, the length, and a zero byte) and hashes the whole thing with SHA-1. You can do the same with `hashlib`:

```python run
import hashlib


def object_id(kind, data):
    """The id git gives an object: SHA-1 of a header plus the raw content."""
    header = f"{kind} {len(data)}\0".encode()
    return hashlib.sha1(header + data).hexdigest()


print(object_id("blob", b"hello\n"))
```
```text
ce013625030ba8dba906f756967f9e9ca394464a
```

The same 40 digits as `git hash-object`. This is the first big idea: **an object's name is a fingerprint of its content.** Two consequences follow at once.

- **The same content is stored once.** Two files with identical bytes, anywhere in the history, share one blob.
- **Content cannot change without its name changing.** If even one byte were different, the hash would be different, so it would be a *different* object.

### 1.3 Commits and trees

Commit the file and ask git what the commit is made of. `git cat-file -t` gives the type of an object, `-p` prints it:

```bash
git commit -m "Add hello"
git cat-file -t HEAD
git cat-file -p HEAD
```

```text
99dce57 Add hello
```

```text
commit
```

```text
tree aaa96ced2d9a1c8e72c56b253a0e2fe78393feb7
author Practice User <practice@example.com> 1767258000 +0000
committer Practice User <practice@example.com> 1767258000 +0000

Add hello
```

(Machine-specific: the hash `99dce57` and the numbers `1767258000 +0000`, which are the date in seconds and the time zone.) A **commit** is a small text object: the id of a **tree**, an author, a committer, and the message. The tree is a list of names:

```bash
git cat-file -p 'HEAD^{tree}'
```

```text
100644 blob ce013625030ba8dba906f756967f9e9ca394464a	hello.txt
```

One line per entry: the file mode (`100644` is a normal file), the type, the id, and the **name**. So the name of a file lives in the tree, and its content lives in the blob. Add a second commit with a folder:

```bash
printf 'hello\nworld\n' > hello.txt
mkdir docs; printf '# Notes\n' > docs/notes.md
git add -A
git commit -m "Add world and notes"
git cat-file -p HEAD
git cat-file -p 'HEAD^{tree}'
```

```text
tree 6453251a602187c06adf259e17bb597de9a48c13
parent 99dce571b8ca4b73043dca23a3a98fee5bf64b15
author Practice User <practice@example.com> 1767261600 +0000
committer Practice User <practice@example.com> 1767261600 +0000

Add world and notes
```

```text
040000 tree 2e004400caa826e16e93097a190330aefc0fb0dc	docs
100644 blob 94954abda49de8615a048f8d2e64b5de848e27a1	hello.txt
```

Two new things. The tree now contains another **tree** (`docs`): folders are trees inside trees. And the commit has a **`parent`** line: the id of the commit that came before it. The first commit had no parent; every later commit names its parent.

Here are the three kinds of objects in one table:

| Object | Holds | Points to |
|---|---|---|
| **blob** | the bytes of one file | nothing |
| **tree** | names, modes and ids of files and sub-folders | blobs and trees |
| **commit** | tree id, parent id(s), author, committer, message | one tree, and its parent commits |

(A fourth kind, the **annotated tag**, is a named, signed pointer to a commit; it is not needed in this chapter.)

### 1.4 Why the whole history is tamper-proof

A commit's text includes its tree id and its parent's id, and the commit's own id is the hash of that text. Recompute the first commit's id from the text that `git cat-file -p` printed, and the tree's id from its one entry (in a tree, git stores each id as 20 raw bytes, not as hex):

```python run
commit_text = (
    "tree aaa96ced2d9a1c8e72c56b253a0e2fe78393feb7\n"
    "author Practice User <practice@example.com> 1767258000 +0000\n"
    "committer Practice User <practice@example.com> 1767258000 +0000\n"
    "\n"
    "Add hello\n"
)
print("commit:", object_id("commit", commit_text.encode()))

tree_data = b"100644 hello.txt\0" + bytes.fromhex("ce013625030ba8dba906f756967f9e9ca394464a")
print("tree  :", object_id("tree", tree_data))
```
```text
commit: 99dce571b8ca4b73043dca23a3a98fee5bf64b15
tree  : aaa96ced2d9a1c8e72c56b253a0e2fe78393feb7
```

Both match what git printed: the commit `99dce571...` and its tree `aaa96ced...`. Now follow the chain. If somebody changed one byte of `hello.txt` in the first commit, its blob id would change, so the tree that lists it would change, so the commit that names the tree would change, so the **next** commit, which names that commit as its parent, would change too, and so on up to today. **A commit id fingerprints the entire history behind it.** This is why rewriting an old commit (section 5 and 6) always gives **new** ids to every commit after it.

### 1.5 The graph

Strip away the trees and blobs and keep only commits and their parent links: that is the **commit graph**. It is a **directed acyclic graph** (DAG): every arrow points from a commit to its parent, back in time, and you can never follow arrows in a circle (a commit cannot be its own ancestor, because its parent had to exist before its id could be computed).

In this chapter, and in the problems of this module, the graph is a plain dictionary: each commit id maps to the **list** of its parents. A normal commit has one parent, the first commit has none, and a **merge commit** has two (section 3):

```python run
graph = {
    "A": [],
    "B": ["A"],
    "C": ["B"],
    "M": ["C", "D"],     # a merge commit: first parent C, second parent D
    "D": ["B"],
}

for commit, parents in graph.items():
    kind = "root" if not parents else "merge" if len(parents) > 1 else "normal"
    print(f"{commit}: parents {parents}  ({kind})")
```
```text
A: parents []  (root)
B: parents ['A']  (normal)
C: parents ['B']  (normal)
M: parents ['C', 'D']  (merge)
D: parents ['B']  (normal)
```

The **order** of the parents matters: the **first parent** is the branch you were on when you merged, the second is the branch you merged in. Section 3.5 uses this.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw git's object store for a repository with two commits. Commit 99dce57 'Add hello' points to tree aaa96ce, which points to blob ce01362 (the text 'hello'). Commit 68b870f 'Add world and notes' has a 'parent' arrow back to 99dce57 and points to tree 6453251, which points to blob 94954ab (hello.txt, 'hello world') and to a sub-tree 2e00440 'docs' with blob 17e0f0d (notes.md). Then animate one change: edit the old blob ce01362 and show how its new id forces a new tree id, a new id for commit 1, and a new id for commit 2, coloured red one after another."

> **Predict the output.** Two files in different folders have exactly the same content. How many blobs does git store for them? And what happens to the blob ids if you rename one file?

<details><summary>Answer</summary>

**One blob.** The id is computed from the content only, so identical content gives the identical id, stored once (`git ls-files -s` shows the same id for both names). Renaming a file changes only the **tree** that lists it (a name is part of a tree entry, not of the blob): the blob id stays the same.

</details>

## 2. Branches and HEAD are pointers

### 2.1 A branch is a file with an id in it

Make a repository with two commits, `A` and `B` (the letters in the messages are there to match the diagrams), and create a branch:

```bash
git branch feature
git branch -v
```

```text
  feature c48d01b B: add a menu
* main    c48d01b B: add a menu
```

Both names point at the same commit, `c48d01b` (machine-specific). Where is the branch kept? In a file:

```bash
cat .git/refs/heads/main .git/refs/heads/feature
```

```text
c48d01b39f5bac7b5fb1f1bf7ab54c5e7c826c8c
c48d01b39f5bac7b5fb1f1bf7ab54c5e7c826c8c
```

A branch is **a file that contains one commit id** (41 bytes with the newline). Creating a branch writes one small file, which is why it is instant whatever the size of the project. Nothing is copied. (Git sometimes moves many refs into one file, `.git/packed-refs`, but the idea stays the same: a name and an id.)

### 2.2 HEAD

**HEAD** is the answer to "where am I?". Usually it does not hold an id; it holds the **name of a branch**:

```bash
git switch feature
cat .git/HEAD
```

```text
Switched to branch 'feature'
```

```text
ref: refs/heads/feature
```

This is the indirection that makes committing work. When you commit, git:

1. writes the new commit object, with the commit HEAD resolves to as its parent;
2. moves **the branch that HEAD names** to the new commit.

HEAD itself does not change: it still says `refs/heads/feature`, and the branch moved under it. Two commits later:

```bash
git branch -v
git log --oneline --graph --all
```

```text
* feature 97d9198 D: finish the feature
  main    c48d01b B: add a menu
```

```text
* 97d9198 D: finish the feature
* b1f7bc9 C: start the feature
* c48d01b B: add a menu
* 864cc60 A: start the app
```

`feature` moved forward twice; `main` stayed at `B`. The graph is a straight line here because `main` has no commit of its own after `B`.

When HEAD holds a **commit id** instead of a branch name, you are in **detached HEAD** state (`git switch --detach <commit>`, or checking out a tag). New commits then move only HEAD, and no branch remembers them once you switch away. swe.01 section 9.5 shows how to get out of it; section 7 here shows how to find such commits again.

### 2.3 Resolving names

Every git command that takes a commit accepts many spellings for one: a full id, a short prefix of one, a branch name, `HEAD`, and **relative** names. `HEAD~1` is "the first parent of HEAD", `HEAD~2` its first parent again, and `HEAD^2` is the **second** parent of a merge commit. `git rev-parse` turns any spelling into a full id. Back in the repository of section 1:

```bash
git rev-parse HEAD HEAD~1 main
```

```text
68b870f236340c041f618a9b593e2e7c48e01557
99dce571b8ca4b73043dca23a3a98fee5bf64b15
68b870f236340c041f618a9b593e2e7c48e01557
```

Modelled in Python, a name is resolved in two steps: if it is a branch, read its id; then follow first parents for each `~`:

```python run
refs = {"main": "C", "feature": "D", "HEAD": "main"}     # HEAD holds a branch name


def resolve(refs, graph, name):
    steps = 0
    if "~" in name:
        name, count = name.split("~")
        steps = int(count or 1)
    while name in refs:                 # follow names until we reach a commit id
        name = refs[name]
    for _ in range(steps):
        name = graph[name][0]           # ~ always follows the FIRST parent
    return name


for spelling in ["HEAD", "main", "feature", "HEAD~1", "HEAD~2", "feature~1"]:
    print(f"{spelling:10s} -> {resolve(refs, graph, spelling)}")
```
```text
HEAD       -> C
main       -> C
feature    -> D
HEAD~1     -> B
HEAD~2     -> A
feature~1  -> B
```

`HEAD` resolves through `main` to `C`. `HEAD~2` walks `C`, then `B`, then `A`. (This tiny resolver ignores `^` and other spellings; the real one knows many more.)

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw four commits A, B, C, D in a line, with arrows pointing back to their parents. Above them, two labels as sticky notes: 'main' on B and 'feature' on D, and a third note 'HEAD' that points to the note 'feature' (not to a commit). Animate a new commit E: E appears after D with an arrow back to D, then the 'feature' note slides from D to E, while the 'HEAD' note keeps pointing at 'feature'. Then show detached HEAD: the 'HEAD' note now points straight at commit B, a commit X is added after B, and when HEAD moves away, X is left with no note at all."

## 3. Fast-forward and three-way merge

### 3.1 Ancestors

A commit's **ancestors** are all the commits you reach by following parent arrows, as far as they go. In this chapter a commit counts as one of its own ancestors (that keeps the formulas short; git's `merge-base --is-ancestor` uses the same convention). Here is the graph of the next demo, with letters for the commits:

```text
* 43d6816 F: fix on main
| * 9de62bd E: topic work
|/  
* 97d9198 D: finish the feature
* b1f7bc9 C: start the feature
* c48d01b B: add a menu
* 864cc60 A: start the app
```

```python run
graph = {
    "A": [], "B": ["A"], "C": ["B"], "D": ["C"],
    "E": ["D"],          # topic: E: topic work
    "F": ["D"],          # main:  F: fix on main
}


def ancestors(graph, tip):
    """Every commit reachable from tip by parent arrows, tip included."""
    seen = set()
    stack = [tip]
    while stack:
        commit = stack.pop()
        if commit not in seen:
            seen.add(commit)
            stack.extend(graph[commit])
    return seen


print(sorted(ancestors(graph, "E")))
print(sorted(ancestors(graph, "F")))
```
```text
['A', 'B', 'C', 'D', 'E']
['A', 'B', 'C', 'D', 'F']
```

The `seen` set matters: in a graph with merges, two paths can reach the same commit, and without the check you would visit it twice (and in a big history, again and again).

### 3.2 Ranges: what is on one branch and not the other

Two very useful git spellings come straight out of ancestor sets. `X..Y` means "commits reachable from `Y` but not from `X`": what `Y` has that `X` does not. `X...Y` (three dots) is the **symmetric difference**: commits on either side but not on both.

```bash
git log --oneline main..topic
git log --oneline topic..main
git log --oneline --left-right main...topic
```

```text
9de62bd E: topic work
```

```text
43d6816 F: fix on main
```

```text
< 43d6816 F: fix on main
> 9de62bd E: topic work
```

(With `--left-right`, `<` marks commits of the left side, `main`, and `>` of the right side.) In Python they are set operations:

```python run
main, topic = "F", "E"
print("main..topic  :", sorted(ancestors(graph, topic) - ancestors(graph, main)))
print("topic..main  :", sorted(ancestors(graph, main) - ancestors(graph, topic)))
print("main...topic :", sorted(ancestors(graph, main) ^ ancestors(graph, topic)))
```
```text
main..topic  : ['E']
topic..main  : ['F']
main...topic : ['E', 'F']
```

The same commits as git: `E` (`9de62bd`) on one side, `F` (`43d6816`) on the other. `main..feature` answers everyday questions: "what will this pull request add?", and, with a remote branch, "what would `git push` send?" (problem p005).

### 3.3 Fast-forward

Go back one step in the demo, to the moment when `feature` had `C` and `D` and `main` still pointed at `B`. `main` is an **ancestor** of `feature`: everything `main` has, `feature` has too. Merging `feature` into `main` needs no new commit. Git simply **moves the `main` pointer forward** to `D`:

```bash
git merge-base --is-ancestor main feature && echo 'main is an ancestor of feature'
git switch main
git merge feature
```

```text
main is an ancestor of feature
```

```text
Updating c48d01b..97d9198
Fast-forward
 feature.txt | 2 ++
 1 file changed, 2 insertions(+)
 create mode 100644 feature.txt
```

```bash
git log --oneline --graph --all
```

```text
* 97d9198 D: finish the feature
* b1f7bc9 C: start the feature
* c48d01b B: add a menu
* 864cc60 A: start the app
```

The graph is unchanged: no commit was created. That is a **fast-forward**, and the rule is short: **merging Y into X fast-forwards exactly when X is an ancestor of Y.** (If you want a merge commit anyway, to record that a branch existed, use `--no-ff`; swe.01 section 5.6.)

### 3.4 The merge base

Now both branches move on: `topic` gets `E`, `main` gets `F`. Neither is an ancestor of the other, so there is nothing to fast-forward. To combine them, git needs a third version to compare with: the **merge base**, the **nearest common ancestor** of the two tips.

```bash
git merge-base main topic
```

```text
97d9198833a70b1ff05dd0bc92cea7d5d6e2bcdb
```

That is `D` (`97d9198`), the commit where the two lines of work split. "Nearest" has a precise meaning: among the common ancestors, keep those that are not an ancestor of another common ancestor.

```python run
def merge_bases(graph, a, b):
    common = ancestors(graph, a) & ancestors(graph, b)
    best = set(common)
    for commit in common:
        # an ancestor of another common ancestor is not "nearest": drop it
        best -= ancestors(graph, commit) - {commit}
    return sorted(best)


def is_fast_forward(graph, current, other):
    return current in ancestors(graph, other)


print("merge base of F and E:", merge_bases(graph, "F", "E"))
print("can main (F) fast-forward to topic (E)?", is_fast_forward(graph, "F", "E"))
print("could B fast-forward to D?", is_fast_forward(graph, "B", "D"))
```
```text
merge base of F and E: ['D']
can main (F) fast-forward to topic (E)? False
could B fast-forward to D? True
```

The code removes, from the common ancestors, everything that lies strictly behind another common ancestor. `A`, `B` and `C` are all behind `D`, so `D` is left alone.

Usually there is exactly one merge base. After **criss-cross merges** (two branches that merged each other at the same time) there can be two "best" common ancestors, neither behind the other: that is why the function returns a list. Git's default strategy, `ort`, handles that case by first merging the two merge bases into a temporary one. Problem p002 asks for one valid answer in that case.

### 3.5 The three-way merge and the merge commit

```bash
git merge topic -m "M: merge topic into main"
```

```text
Merge made by the 'ort' strategy.
 topic.txt | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 topic.txt
```

```bash
git log --oneline --graph --all
git cat-file -p HEAD
```

```text
*   147eab2 M: merge topic into main
|\  
| * 9de62bd E: topic work
* | 43d6816 F: fix on main
|/  
* 97d9198 D: finish the feature
* b1f7bc9 C: start the feature
* c48d01b B: add a menu
* 864cc60 A: start the app
```

```text
tree 84d3dd5871fc74ca8ec3c1247efa3f839f04a99a
parent 43d6816628f69c2680fc9b6e62d1772f566c2ec3
parent 9de62bd8fe4ae296359ee80757d028ec6cbdc214
author Practice User <practice@example.com> 1767315600 +0000
committer Practice User <practice@example.com> 1767315600 +0000

M: merge topic into main
```

(Machine-specific: hashes and dates.) The new commit `M` has **two `parent` lines**: first `F` (`43d6816`, the branch we were on), then `E` (`9de62bd`, the branch we merged in). Its tree is the **combined** content.

How did git combine them? It looked at **three** versions of every file: the merge base `D`, ours `F`, theirs `E`. For each part of each file:

| Base (`D`) | Ours (`F`) | Theirs (`E`) | Result |
|---|---|---|---|
| x | x | x | x (nobody changed it) |
| x | **y** | x | y (only we changed it) |
| x | x | **z** | z (only they changed it) |
| x | **y** | **y** | y (both made the same change) |
| x | **y** | **z** | **conflict** (both changed it, differently) |

This is why the base is essential. With only two versions, `y` and `z`, git could not tell who changed what. With the base, it can see that "only they changed it" and take their side without asking. Section 4 looks at the last row.

### 3.6 First parents tell the story of a branch

Because the first parent of a merge is always "the branch I was on", following **only first parents** from `main` gives the history of `main` itself, with each merged branch folded into one merge commit:

```bash
git log --oneline --first-parent
```

```text
147eab2 M: merge topic into main
43d6816 F: fix on main
97d9198 D: finish the feature
b1f7bc9 C: start the feature
c48d01b B: add a menu
864cc60 A: start the app
```

`E` is missing: it reached `main` only through the merge `M`. A team that merges pull requests into `main` can read `git log --first-parent main` as "one line per merged pull request". `M^2` (the second parent) leads into the merged branch:

```bash
git log --oneline -3 HEAD^2
```

```text
9de62bd E: topic work
97d9198 D: finish the feature
b1f7bc9 C: start the feature
```

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw commits A-B-C-D in a line, then a fork: E (on branch 'topic') and F (on branch 'main') both have D as parent. Highlight the ancestors of E in blue and the ancestors of F in yellow; the overlap A, B, C, D is green, and D, the nearest green commit, gets a star labelled 'merge base'. Then animate the merge: a new commit M appears with a thick arrow to F labelled 'parent 1' and a thin arrow to E labelled 'parent 2', and the 'main' label moves from F to M. Finally, show 'git log --first-parent' as a path that follows only thick arrows: M, F, D, C, B, A."

> **Predict the output.** `main` points at `C` and `feature` at `E`, with history `A-B-C` and `B-D-E`. (1) What is the merge base? (2) Does `git merge feature` on `main` fast-forward? (3) What does `git log --oneline feature..main` list?

<details><summary>Answer</summary>

(1) `B`: it is the nearest commit that both `C` and `E` can reach. (2) **No**: `C` is not an ancestor of `E` (`E`'s ancestors are `E, D, B, A`), so git makes a merge commit with parents `C` and `E`. (3) Only `C`: it is the one commit reachable from `main` but not from `feature`.

</details>

## 4. Conflicts and markers

### 4.1 A conflict, from the inside

A fresh repository with one file, `item.txt`. A branch `sale` and `main` both change it:

```bash
git show HEAD~1:item.txt     # the base
git show main:item.txt       # ours
git show sale:item.txt       # theirs
```

```text
--- base
title: Shop
price: 10
colour: red
size: M
--- main (ours)
title: Corner Shop
price: 12
colour: red
size: M
--- sale (theirs)
title: Shop
price: 8
colour: red
size: L
```

Read the three versions line by line, with the table of section 3.5 in mind:

- `title`: only `main` changed it (`Corner Shop`).
- `price`: **both** changed it, to `12` and to `8`. A real conflict.
- `colour`: nobody changed it.
- `size`: only `sale` changed it (`L`).

```bash
git merge sale -m "merge sale"
```

```text
Auto-merging item.txt
CONFLICT (content): Merge conflict in item.txt
Automatic merge failed; fix conflicts and then commit the result.
```

The merge stops with exit code 1. Git has done what it could and left the rest to you:

```bash
git status
cat item.txt
```

```text
On branch main
You have unmerged paths.
  (fix conflicts and run "git commit")
  (use "git merge --abort" to abort the merge)

Unmerged paths:
  (use "git add <file>..." to mark resolution)
	both modified:   item.txt

no changes added to commit (use "git add" and/or "git commit -a")
```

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

Between `<<<<<<< HEAD` and `=======` is **our** side (the branch we are on); between `=======` and `>>>>>>> sale` is **their** side. Below the markers, `size: L` was merged **without** asking: only one side touched it.

Look again at the title. Only `main` changed it, yet it is **inside** the conflict. That is not a mistake. Git compares **regions** of lines, not single lines: our change covers lines 1 and 2 (`title` and `price`), their change covers line 2, and the two regions **overlap**, so the whole region becomes one conflict. The same happens when two changes merely **touch** (one ends on the line just before the other begins). Changes separated by at least one untouched line are merged on their own: that is why `size` went through.

### 4.2 Where the three versions are kept

During a conflict the index holds **three** versions of the file, called **stages**: 1 is the base, 2 is ours, 3 is theirs:

```bash
git ls-files -s item.txt
```

```text
100644 7f1b3d0a0f904459dfae63797a659072bd5e30fb 1	item.txt
100644 25f7d9954637df514aa2732c889fc7835ec17a71 2	item.txt
100644 a99340b3214d1f8fea80190dde47fe6cf4768baf 3	item.txt
```

```bash
for s in 1 2 3; do echo "--- stage $s"; git show :$s:item.txt; done
```

```text
--- stage 1
title: Shop
price: 10
colour: red
size: M
--- stage 2
title: Corner Shop
price: 12
colour: red
size: M
--- stage 3
title: Shop
price: 8
colour: red
size: L
```

So nothing is lost while you resolve: `git checkout --ours item.txt` or `--theirs` copies one complete side back into the working folder, and `git merge --abort` returns to the state before the merge.

### 4.3 See the base too: diff3 style

The default markers show ours and theirs but **not** the base, so you cannot see what each side changed. One setting adds the base in a third section:

```bash
git merge --abort
git config merge.conflictStyle diff3
git merge sale -m "merge sale"
cat item.txt
```

```text
<<<<<<< HEAD
title: Corner Shop
price: 12
||||||| b66858b
title: Shop
price: 10
=======
title: Shop
price: 8
>>>>>>> sale
colour: red
size: L
```

Now the middle part, after `|||||||` and the base commit's id, shows the original. Reading it, it is clear that `main` changed both the title and the price, and `sale` changed only the price. A good resolution keeps the new title and decides on the price. (There is also `zdiff3`, which moves lines that are identical on both sides out of the conflict. Either one is a good default for your global git config.)

### 4.4 Resolve and finish

Write the file as it should be, then look at the **combined diff**:

```bash
printf 'title: Corner Shop\nprice: 9\ncolour: red\nsize: L\n' > item.txt
git diff
```

```text
diff --cc item.txt
index 25f7d99,a99340b..0000000
--- a/item.txt
+++ b/item.txt
@@@ -1,4 -1,4 +1,4 @@@
 -title: Shop
 -price: 8
 +title: Corner Shop
- price: 12
++price: 9
  colour: red
- size: M
+ size: L
```

A combined diff has **two** columns of `+` and `-`: the first compares with ours, the second with theirs. `++price: 9` means the line is new compared with **both** sides (we invented a third price). `size: L` has a `+` in the first column only: it is new compared with ours, but the same as theirs. Then mark the file resolved by adding it, and commit:

```bash
git add item.txt
git commit --no-edit
git log --oneline --graph
cat item.txt
```

```text
[main 01ab778] merge sale
```

```text
*   01ab778 merge sale
|\  
| * fb1b767 sale: cheaper, size L
* | a0142fa main: dearer, new title
|/  
* b66858b base item
```

```text
title: Corner Shop
price: 9
colour: red
size: L
```

swe.01 section 6 has more on the everyday side: editor support, `--ours`/`--theirs`, and how to avoid conflicts.

### 4.5 The algorithm on its own: git merge-file

The merge of one file does not need a repository at all. `git merge-file` takes three files (ours, base, theirs) and prints the merge, with exit code 0 when it is clean and the number of conflicts otherwise:

```bash
git merge-file -p ours.txt base.txt theirs.txt
```

```text
a
B
c
d
E
exit: 0
```

```text
a
b
<<<<<<< ours
X
=======
Y
>>>>>>> theirs
d
e
exit: 1
```

```text
a
b
X
d
e
exit: 0
```

(Base `a b c d e`. First: ours changed `b`, theirs changed `e`, clean. Second: both changed `c`, to `X` and `Y`: a conflict. Third: both changed `c` to `X`: the **same** change on both sides is not a conflict.)

We tried four more pairs with `git merge-file` on the base `a b c d`. Here are the results:

| Ours | Theirs | Git's result |
|---|---|---|
| `A b c d` | `a B c d` (neighbouring line) | conflict |
| `A b c d` | `a b C d` (one untouched line between) | clean: `A b C d` |
| `a b c d x` | `a b c d y` (both append) | conflict |
| `a c d` (deletes `b`) | `a b C d` | conflict |

Here is the rule from section 4.1 as code. `difflib.SequenceMatcher` (the standard library's diff) gives each side's changes as regions of the base. Then the changes of both sides are grouped into **clusters** that overlap or touch, and each cluster is decided with the table of section 3.5:

```python run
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


base = ["title: Shop", "price: 10", "colour: red", "size: M"]
ours = ["title: Corner Shop", "price: 12", "colour: red", "size: M"]
theirs = ["title: Shop", "price: 8", "colour: red", "size: L"]
merged, conflicts = three_way_merge(base, ours, theirs)
print("\n".join(merged))
print("conflicts:", conflicts)
print()
for ours, theirs in [("A b c d", "a B c d"), ("A b c d", "a b C d"),
                     ("a b c d x", "a b c d y"), ("a c d", "a b C d")]:
    merged, conflicts = three_way_merge("a b c d".split(), ours.split(), theirs.split())
    print(f"{ours:10s} + {theirs:10s} -> {conflicts} conflict(s): {' '.join(merged)}")
```
```text
<<<<<<< ours
title: Corner Shop
price: 12
=======
title: Shop
price: 8
>>>>>>> theirs
colour: red
size: L
conflicts: 1

A b c d    + a B c d    -> 1 conflict(s): <<<<<<< ours A b ======= a B >>>>>>> theirs c d
A b c d    + a b C d    -> 0 conflict(s): A b C d
a b c d x  + a b c d y  -> 1 conflict(s): a b c d <<<<<<< ours x ======= y >>>>>>> theirs
a c d      + a b C d    -> 1 conflict(s): a <<<<<<< ours c ======= b C >>>>>>> theirs d
```

The first result is the same as git's `item.txt`, line for line: the title is caught in the price conflict, and `size: L` goes through. The four short cases agree with the table above. (The real merge has many refinements, such as smarter diffs, rename detection and whole-file cases, but its core is this clustering.)

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw three columns of four lines each, labelled BASE (title: Shop, price: 10, colour: red, size: M), OURS (title: Corner Shop, price: 12, colour: red, size: M) and THEIRS (title: Shop, price: 8, colour: red, size: L). Shade each changed line: OURS lines 1-2 in orange as one region, THEIRS line 2 in purple and line 4 in purple. Show the orange region and the first purple region overlapping on line 2 and fusing into one red box labelled CONFLICT, while the purple 'size: L' flows alone into the result column. The result column shows the conflict markers around the title and price lines, then colour: red and size: L."

> **Predict the output.** Base `a b c d e`. Ours deletes `c`. Theirs changes `e` to `E`. Is the merge clean, and what is the result?

<details><summary>Answer</summary>

**Clean**: `a b d E`. Ours changes the base region of line 3 only (`c`), theirs changes line 5 only (`e`). Line 4 (`d`) is untouched between them, so the two clusters neither overlap nor touch, and each side's change is applied alone.

</details>

## 5. Rebase versus merge

### 5.1 Rebase replays commits

A merge **joins** two lines of history with a new commit. A **rebase** **replays** your commits, one by one, on top of another commit, as if you had started your work there. A repository where `feature` and `main` have both moved on:

```bash
git log --oneline --graph --all
git log --format='%h %s  (parent %p)' main..feature
```

```text
* 244723b E: fix on main
| * e9ad1e7 D: feature part 2
| * 6edde19 C: feature part 1
|/  
* 7db5ef0 B: menu
* ac40f19 A: start
```

```text
e9ad1e7 D: feature part 2  (parent 6edde19)
6edde19 C: feature part 1  (parent 7db5ef0)
```

```bash
git switch feature
git rebase main
git log --oneline --graph --all
git log --format='%h %s  (parent %p)' main..feature
```

```text
Rebasing (1/2)
Rebasing (2/2)
Successfully rebased and updated refs/heads/feature.
```

```text
* 383ce2a D: feature part 2
* 8d26eeb C: feature part 1
* 244723b E: fix on main
* 7db5ef0 B: menu
* ac40f19 A: start
```

```text
383ce2a D: feature part 2  (parent 8d26eeb)
8d26eeb C: feature part 1  (parent 244723b)
```

(Machine-specific: hashes.) Compare the ids. Before, `C` was `6edde19` with parent `7db5ef0` (`B`). After, `C` is `8d26eeb` with parent `244723b` (`E`). The message and the change are the same, but the **parent** is different, so (section 1.4) the commit is a **new object** with a new id. Rebase does not move commits: it **creates copies** and moves the branch pointer to the copies.

### 5.2 The old commits are still there

```bash
git log --oneline -2 ORIG_HEAD
git reflog -6
```

```text
e9ad1e7 D: feature part 2
6edde19 C: feature part 1
```

```text
383ce2a HEAD@{0}: rebase (finish): returning to refs/heads/feature
383ce2a HEAD@{1}: rebase (pick): D: feature part 2
8d26eeb HEAD@{2}: rebase (pick): C: feature part 1
244723b HEAD@{3}: rebase (start): checkout main
e9ad1e7 HEAD@{4}: checkout: moving from main to feature
244723b HEAD@{5}: commit: E: fix on main
```

`ORIG_HEAD` (a pointer git sets before dangerous moves) still names the old `D`, `e9ad1e7`, and the **reflog** (section 7) recorded every step: start, pick, pick, finish. If the rebase went wrong, `git reset --hard ORIG_HEAD` would bring the old branch back.

How does git know that the old `D` and the new `D` are "the same change"? It compares a **patch id**: a hash of the change itself, ignoring line numbers and the parent:

```bash
git show HEAD | git patch-id --stable
git show ORIG_HEAD | git patch-id --stable
```

```text
25e76c257998ddd107b24edb1c1327a768bc6f9e 383ce2aa3384bfcdb7e524a1bc9825225a7b31ba
25e76c257998ddd107b24edb1c1327a768bc6f9e e9ad1e7633014bdb396505b2a8894c48d3934a37
```

Same patch id (the first column), different commit ids (the second column). This is how a rebase can **skip** a commit whose change is already in the target (section 8.2 shows it happening).

### 5.3 Planning a rebase

Which commits does `git rebase main` replay? Exactly `main..feature` (section 3.2), **oldest first**, minus those whose change is already in `main`. As Python, with the `patch` dictionary standing in for patch ids:

```python run
graph = {"A": [], "B": ["A"], "C": ["B"], "D": ["C"], "E": ["B"]}
patch = {"A": "p-A", "B": "p-B", "C": "p-C", "D": "p-D", "E": "p-E"}


def rebase_plan(graph, patch, branch_tip, onto):
    to_replay = ancestors(graph, branch_tip) - ancestors(graph, onto)
    already = {patch[c] for c in ancestors(graph, onto)}
    order = []
    commit = branch_tip
    while commit in to_replay:            # walk back along first parents
        order.append(commit)
        commit = graph[commit][0]
    order.reverse()                       # replay oldest first
    return [c for c in order if patch[c] not in already]


print("replay:", rebase_plan(graph, patch, "D", "E"))
patch["E"] = "p-C"                        # pretend E is a cherry-pick of C
print("replay:", rebase_plan(graph, patch, "D", "E"))
```
```text
replay: ['C', 'D']
replay: ['D']
```

The first plan is the rebase we ran: `C` then `D`. In the second, `E` carries the same change as `C`, so only `D` is replayed. (The walk along first parents is enough for a branch without merges; a rebase of merges is a longer story, see `--rebase-merges` in the git documentation.)

### 5.4 Merge or rebase?

After the rebase, `main` can fast-forward to `feature`, and the history is one straight line:

```bash
git switch main
git merge --ff-only feature
git log --oneline --graph
```

```text
Updating 244723b..383ce2a
Fast-forward
 feat.txt | 2 ++
 1 file changed, 2 insertions(+)
 create mode 100644 feat.txt
```

```text
* 383ce2a D: feature part 2
* 8d26eeb C: feature part 1
* 244723b E: fix on main
* 7db5ef0 B: menu
* ac40f19 A: start
```

Compare with the merge of section 3.5, which kept the fork and added `M`. Both are correct, and they record different things:

| | Merge | Rebase |
|---|---|---|
| History shape | true: shows that work happened in parallel | rewritten: looks as if it happened in a line |
| Existing commits | untouched | **replaced** by copies with new ids |
| Conflicts | resolved once, in the merge commit | possibly once **per replayed commit** |
| Safe on shared branches | yes | **no**, unless everyone agrees |
| Reading the log | more branches, merge commits | a straight line, easier to bisect |

**The golden rule of rebasing:** do not rebase commits that other people already have (pushed and possibly built on). Their copies still have the old ids. When they pull, git sees two different histories with the same changes, and the result is duplicated commits, conflicts that were already solved, or (with a careless force-push) their work disappearing from the server (section 10.3). Rebase **your own, unshared** work freely, for example to tidy a branch before you open a pull request.

> **Predict the output.** `main` is `A-B-E`, `feature` is `A-B-C-D`. You run `git rebase main` on `feature`, then `git log --oneline main..feature`. How many lines, and are the ids of `C` and `D` the same as before?

<details><summary>Answer</summary>

**Two lines**, the new copies of `D` and `C` (newest first). Their ids are **different** from before: their parents changed (`C`'s parent is now `E`), so their content changed, so their hash changed. The old `C` and `D` still exist, reachable from the reflog and `ORIG_HEAD`.

</details>

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw a fork: A-B, then E on 'main', and C-D on 'feature' (C's parent is B). Animate 'git rebase main': copies C' and D' appear one by one after E (C' with a parent arrow to E, D' to C'), each copy with a new id label (8d26eeb, 383ce2a) next to the faded original (6edde19, e9ad1e7). Then the 'feature' label jumps from D to D'. The old C and D stay on screen in grey, with a small tag 'still in the reflog'. Finally, show 'main' fast-forwarding from E to D' along a straight line."

## 6. Interactive rebase and squash

### 6.1 The todo list

`git rebase -i` is the same replay, but it first shows you the **plan** as a text file, the **todo list**, and lets you edit it. A branch with four commits, one of them a work-in-progress and one a debugging leftover:

```bash
git log --oneline
```

```text
2a1e9d0 temp debug notes
3795c53 Add logout
9bd4758 WIP
cdcb278 Add login form
abec40d Start app
```

`git rebase -i main` opens an editor with this file (the comment lines are git's built-in help):

```text
pick cdcb278 # Add login form
pick 9bd4758 # WIP
pick 3795c53 # Add logout
pick 2a1e9d0 # temp debug notes

# Rebase abec40d..2a1e9d0 onto abec40d (4 commands)
#
# Commands:
# p, pick <commit> = use commit
# r, reword <commit> = use commit, but edit the commit message
# e, edit <commit> = use commit, but stop for amending
# s, squash <commit> = use commit, but meld into previous commit
# f, fixup [-C | -c] <commit> = like "squash" but keep only the previous
#                    commit's log message, unless -C is used, in which case
#                    keep only this commit's message; -c is same as -C but
#                    opens the editor
# x, exec <command> = run command (the rest of the line) using shell
# b, break = stop here (continue rebase later with 'git rebase --continue')
# d, drop <commit> = remove commit
# l, label <label> = label current HEAD with a name
# t, reset <label> = reset HEAD to a label
# m, merge [-C <commit> | -c <commit>] <label> [# <oneline>]
#         create a merge commit using the original merge commit's
#         message (or the oneline, if no original merge commit was
#         specified); use -c <commit> to reword the commit message
# u, update-ref <ref> = track a placeholder for the <ref> to be updated
#                       to this position in the new commits. The <ref> is
#                       updated at the end of the rebase
#
# These lines can be re-ordered; they are executed from top to bottom.
#
# If you remove a line here THAT COMMIT WILL BE LOST.
#
# However, if you remove everything, the rebase will be aborted.
#
```

Each line is a **command** and a commit, **oldest first** (the opposite of `git log`). The file is executed from top to bottom: `pick` replays a commit as it is; `squash` replays it and melts it into the commit **above** it; `drop` leaves it out. We change the plan to this, save, and close:

```text
pick cdcb278 # Add login form
squash 9bd4758 # WIP
pick 3795c53 # Add logout
drop 2a1e9d0 # temp debug notes
```

(We did it with a script set in `GIT_SEQUENCE_EDITOR`, so that the run is repeatable; with a normal editor you would type the words.) Because of the `squash`, git opens the editor a second time for the combined message:

```text
# This is a combination of 2 commits.
# This is the 1st commit message:

Add login form

# This is the commit message #2:

WIP

# Please enter the commit message for your changes. Lines starting
# with '#' will be ignored, and an empty message aborts the commit.
#
# Date:      Sun Jan 4 08:00:00 2026 +0000
#
# interactive rebase in progress; onto abec40d
# Last commands done (2 commands done):
#    pick cdcb278 # Add login form
#    squash 9bd4758 # WIP
# Next commands to do (2 remaining commands):
#    pick 3795c53 # Add logout
#    drop 2a1e9d0 # temp debug notes
# You are currently rebasing branch 'login' on 'abec40d'.
#
# Changes to be committed:
#	new file:   login.py
#
```

We keep only `Add login form` as the message. The run:

```text
Rebasing (2/4)
[detached HEAD b683c68] Add login form
 Date: Sun Jan 4 08:00:00 2026 +0000
 1 file changed, 2 insertions(+)
 create mode 100644 login.py
Rebasing (3/4)
Rebasing (4/4)
Successfully rebased and updated refs/heads/login.
```

```bash
git log --oneline
git ls-files
cat login.py
```

```text
b3fc960 Add logout
b683c68 Add login form
abec40d Start app
```

```text
app.py
login.py
```

```text
def login(): pass
# tpyo
def logout(): pass
```

Four commits became two. `debug.txt` is gone (its commit was dropped). And note what `squash` did **not** do: the content of the `WIP` commit (the line `# tpyo`) is still in `login.py`. **Squash combines changes; it does not remove them.** It changes how the history is cut into commits, not what the code is. To remove a change, use `drop`, or edit the code and commit.

### 6.2 fixup and autosquash

The most common use of an interactive rebase is "I forgot something in an earlier commit". Git has a shortcut. Make the correction, and commit it with `--fixup` and the commit it belongs to:

```bash
git add logout_fix.py
git commit --fixup HEAD
git log --oneline
```

```text
[login 70657d5] fixup! Add logout
 1 file changed, 2 insertions(+)
 create mode 100644 logout_fix.py
```

```text
70657d5 fixup! Add logout
b3fc960 Add logout
b683c68 Add login form
abec40d Start app
```

The message `fixup! Add logout` is a note to a later rebase. With `--autosquash`, git moves the fixup commit under its target and marks it `fixup` (like `squash`, but it keeps only the target's message) before the todo list even reaches you:

```bash
git rebase -i --autosquash main
git log --oneline
```

```text
Rebasing (3/3)
Successfully rebased and updated refs/heads/login.
```

```text
e1150bc Add logout
b683c68 Add login form
abec40d Start app
```

`Add logout` now contains the fix, and has a new id, `e1150bc` (machine-specific). swe.01 sections 7.5 to 7.8 cover `reword`, `edit` and `--amend` step by step.

### 6.3 The todo list as a program

A todo list is a small program, and you can run it on a list of commits. Each commit here is a pair `(message, change)`:

```python run
def run_todo(commits, todo):
    """commits: {id: (message, changes)}; todo: [(command, id), ...] oldest first."""
    result = []
    for command, cid in todo:
        message, change = commits[cid]
        if command == "pick":
            result.append([message, [change]])
        elif command == "squash":
            if not result:
                raise ValueError(f"cannot squash {cid}: there is no commit before it")
            result[-1][0] += "\n\n" + message
            result[-1][1].append(change)
        elif command == "drop":
            continue
        else:
            raise ValueError(f"unknown command {command!r}")
    return result


commits = {
    "c1": ("Add login form", "+login"),
    "c2": ("WIP", "+typo"),
    "c3": ("Add logout", "+logout"),
    "c4": ("temp debug notes", "+debug"),
}
todo = [("pick", "c1"), ("squash", "c2"), ("pick", "c3"), ("drop", "c4")]
for message, parts in run_todo(commits, todo):
    print(repr(message), parts)

try:
    run_todo(commits, [("squash", "c2"), ("pick", "c1")])
except ValueError as error:
    print("ValueError:", error)
```
```text
'Add login form\n\nWIP' ['+login', '+typo']
'Add logout' ['+logout']
ValueError: cannot squash c2: there is no commit before it
```

The same shape as the real run: two commits, the first carrying both changes. (Here the messages are joined as git proposes them; in the real run we then edited the combined message down to one line.) A `squash` on the first line has nothing to melt into, and git refuses it too. Problem p013 extends this with `reword`.

## 7. reset, revert and the reflog

### 7.1 reset moves the branch, and then maybe more

`git reset <commit>` always does the same first step: it **moves the branch that HEAD names** to `<commit>`. The mode decides how much more it does:

| Mode | Moves the branch | Resets the index (staging area) | Resets the working folder |
|---|---|---|---|
| `--soft` | yes | no | no |
| `--mixed` (the default) | yes | yes | no |
| `--hard` | yes | yes | **yes** |

A history `one`, `two`, `three`, each commit adding a line to `notes.txt`. Run each mode with `HEAD~1`, starting each time from `three`:

```bash
git reset --soft HEAD~1
git log --oneline; git status --short; cat notes.txt
```

```text
dce2223 two
4b0462c one
--- status
M  notes.txt
--- file
one
two
three
```

```bash
git reset --mixed HEAD~1
```

```text
dce2223 two
4b0462c one
--- status
 M notes.txt
--- file
one
two
three
```

```bash
git reset --hard HEAD~1
```

```text
HEAD is now at dce2223 two
```

```text
dce2223 two
4b0462c one
--- status
--- file
one
two
```

Read the status column. After `--soft`, `M ` (left column): the change of `three` is **staged**, ready to be committed again, which makes `--soft` the tool for "redo the last commit differently". After `--mixed`, ` M` (right column): the change is in the file but **not staged**. After `--hard`, nothing: the index and the file were reset too, and the line `three` is gone from the working folder.

`--hard` is the one that can **lose work**: anything you had changed and **never committed** is overwritten, and git has no copy of it. Commits, on the other hand, are not lost by a reset. They are only no longer on the branch.

### 7.2 The reflog: where HEAD has been

Every time HEAD or a branch moves, git writes a line in the **reflog**, a log of positions kept in `.git/logs`:

```bash
git reflog
```

```text
dce2223 HEAD@{0}: reset: moving to HEAD~1
af683ef HEAD@{1}: reset: moving to af683ef6edb67afffa22cacaff9ca2465317fcfd
dce2223 HEAD@{2}: reset: moving to HEAD~1
af683ef HEAD@{3}: reset: moving to af683ef6edb67afffa22cacaff9ca2465317fcfd
dce2223 HEAD@{4}: reset: moving to HEAD~1
af683ef HEAD@{5}: commit: three
dce2223 HEAD@{6}: commit: two
4b0462c HEAD@{7}: commit (initial): one
```

Read it from the bottom up. Three commits, then our experiment: five resets (`soft` to `HEAD~1`, back to `three`, `mixed`, back, `hard`). `HEAD@{n}` means "where HEAD was n moves ago". So `HEAD@{1}` is `three` (`af683ef`), right before the hard reset:

```bash
git reset --hard 'HEAD@{1}'
git log --oneline
```

```text
HEAD is now at af683ef three
```

```text
af683ef three
dce2223 two
4b0462c one
```

The "lost" commit is back. The reflog is **local** (it is not pushed or cloned) and entries expire: by default after **90 days**, or **30 days** for commits that are no longer on any branch (the settings `gc.reflogExpire` and `gc.reflogExpireUnreachable`).

### 7.3 revert: undo by adding

`reset` rewrites the branch, which is fine on your own branch and harmful on a shared one (the golden rule of section 5.4 applies). On shared history, undo with **`git revert`**: it makes a **new** commit that applies the opposite change.

```bash
git log --oneline
git revert --no-edit HEAD~1
git log --oneline
```

```text
77869d8 four
7acaf28 Turn on debug mode
af683ef three
dce2223 two
4b0462c one
```

```text
[main a327f01] Revert "Turn on debug mode"
 Date: Mon Jan 5 08:00:00 2026 +0000
 1 file changed, 1 deletion(-)
 delete mode 100644 config.txt
```

```text
a327f01 Revert "Turn on debug mode"
77869d8 four
7acaf28 Turn on debug mode
af683ef three
dce2223 two
4b0462c one
```

```bash
git show --stat --format='%h %s%n%n%b' HEAD
```

```text
a327f01 Revert "Turn on debug mode"

This reverts commit 7acaf28b7a83d505a4659df7199a6093b24e46e8.


 config.txt | 1 -
 1 file changed, 1 deletion(-)
```

`Turn on debug mode` is still in the history, followed (one commit later) by its exact opposite, with a message that names the commit it reverts. No id changed, so nobody who already pulled is affected. That is the trade: a revert keeps the history honest at the cost of two commits that cancel each other.

### 7.4 Rescue a deleted branch

Now the disaster that the reflog was made for. A branch `experiment` with two commits, never merged:

```bash
git branch -d experiment
```

```text
error: the branch 'experiment' is not fully merged
hint: If you are sure you want to delete it, run 'git branch -D experiment'
hint: Disable this message with "git config set advice.forceDeleteBranch false"
```

`-d` refuses: the branch has commits that no other branch contains. `-D` forces it:

```bash
git branch -D experiment
```

```text
Deleted branch experiment (was 478fe87).
```

The branch file is gone, and with it the last name for those commits. They are now **unreachable**: no branch, tag or HEAD leads to them. `git fsck` can list objects like that (with `--no-reflogs`, it also ignores the reflog as a way to reach them):

```bash
git fsck --unreachable --no-reflogs
```

```text
unreachable commit 478fe8735d214228f59183116e8aa093fe625819
unreachable blob 5bd90da14792ba2c041f1212927b8e9571c9c283
unreachable tree 1d9aeb4c6d161890883c7e97a5baaa2e23f38e37
unreachable tree 6609bf117d0ed7dcc2db4cbc7e801ad9569af8bb
unreachable blob fb5d89476ce2c44d4e690754570ecf2b66ada9db
unreachable commit bb4e34a8b474a49da5b60e749685185446cda1ef
```

Two commits, and the trees and blobs that only they used. The objects are all still in `.git/objects`. Even more convenient: git printed the id when it deleted the branch (`was 478fe87`), and the reflog remembers where HEAD was:

```bash
git reflog -4
```

```text
a327f01 HEAD@{0}: checkout: moving from experiment to main
478fe87 HEAD@{1}: commit: experiment: even bolder
bb4e34a HEAD@{2}: commit: experiment: a bold idea
a327f01 HEAD@{3}: checkout: moving from main to experiment
```

`HEAD@{1}` is the last commit made on the branch. Give it a name again:

```bash
git branch experiment 'HEAD@{1}'
git log --oneline -3 experiment
```

```text
478fe87 experiment: even bolder
bb4e34a experiment: a bold idea
a327f01 Revert "Turn on debug mode"
```

The branch is back, with both commits.

### 7.5 What garbage collection may delete

Unreachable objects are not kept forever. `git gc` (which git runs by itself from time to time) deletes objects that are **not reachable from any ref and not from any reflog entry**, once they are old enough (by default, two weeks, the setting `gc.pruneExpire`). Reachability is the ancestor walk of section 3.1, started from many places at once:

```python run
graph = {"one": [], "two": ["one"], "three": ["two"],
         "idea": ["three"], "bolder": ["idea"],       # the deleted branch
         "old": ["two"]}                               # left behind by a reset, long ago


def reachable(graph, starts):
    seen = set()
    for start in starts:
        seen |= ancestors(graph, start)
    return seen


refs = {"main": "three"}
reflog = ["three", "bolder", "idea"]            # HEAD positions still in the reflog
print("unreachable from refs      :", sorted(set(graph) - reachable(graph, refs.values())))
print("unreachable from refs+logs :",
      sorted(set(graph) - reachable(graph, list(refs.values()) + reflog)))
```
```text
unreachable from refs      : ['bolder', 'idea', 'old']
unreachable from refs+logs : ['old']
```

The deleted branch's commits are safe while the reflog names them; `old` is reachable from nothing and is what `gc` may remove. Problem p011 asks for this function. The practical rule: **a commit you made is very hard to lose in git, but changes you never committed are easy to lose.** Commit early, even as WIP: you can squash it later (section 6).

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw three stacked boxes labelled BRANCH POINTER, INDEX and WORKING FOLDER, each showing whether it holds the commit 'three' or 'two'. Animate three runs from the same start: 'reset --soft HEAD~1' changes only the top box; '--mixed' changes the top two; '--hard' changes all three, and a small cloud labelled 'uncommitted edits' disappears from the bottom box with a red warning. Then show the reflog as a vertical timeline of HEAD positions (HEAD@{0}, HEAD@{1}, ...) with a hand picking HEAD@{1} and the branch pointer jumping back to 'three'."

> **Predict the output.** You run `git reset --hard HEAD~3` on your own branch by mistake, then immediately `git reflog -2`. What is in the two lines, and what single command undoes the mistake?

<details><summary>Answer</summary>

`HEAD@{0}` is the reset itself (`reset: moving to HEAD~3`), at the commit three steps back; `HEAD@{1}` is where you were before it, the commit you lost. `git reset --hard 'HEAD@{1}'` moves the branch back. (Only committed work comes back this way. Uncommitted changes that `--hard` overwrote are gone.)

</details>

## 8. stash and cherry-pick

Both are covered as workflows in swe.01 section 8. Here is what they are in the graph.

### 8.1 cherry-pick copies one commit

`git cherry-pick X` replays **one** commit on top of HEAD: the same idea as a rebase, for a single commit. A fix was made on `feature`, and `main` needs it now, without the unfinished feature:

```bash
git cherry-pick -x <id-of-the-fix>
git log -1 --format='%h %s%n%n%b'
git log --oneline --graph --all
```

```text
[main 4f435a7] Fix crash on empty cart
 Date: Tue Jan 6 10:00:00 2026 +0000
 1 file changed, 1 insertion(+)
 create mode 100644 fix.txt
```

```text
4f435a7 Fix crash on empty cart

(cherry picked from commit d989a8af8a4c70ff0b2a33d929bc2d6d54fc5e0e)
```

```text
* 4f435a7 Fix crash on empty cart
* 603bcef B: main moves on
| * 1dc0432 Big unfinished feature
| * d989a8a Fix crash on empty cart
|/  
* 7f06845 A: start
```

The fix now exists twice: `d989a8a` on `feature` and `4f435a7` on `main`, two ids for the same change (the parents differ). `-x` adds the line `(cherry picked from commit ...)` to the message, which is a good habit: anyone can see where the copy came from. `git cherry` compares by patch id and marks commits of `feature` that `main` already has with `-`:

```bash
git cherry -v main feature
```

```text
- d989a8af8a4c70ff0b2a33d929bc2d6d54fc5e0e Fix crash on empty cart
+ 1dc04320006243df3ab0d85845a94cdc4e75a05b Big unfinished feature
```

### 8.2 The rebase skips what is already there

Now rebase `feature` onto `main`. Its fix is already on `main` (same patch id), so the plan of section 5.3 drops it:

```bash
git switch feature
git rebase main
git log --oneline --graph --all
```

```text
warning: skipped previously applied commit d989a8a
hint: use --reapply-cherry-picks to include skipped commits
hint: Disable this message with "git config set advice.skippedCherryPicks false"
Rebasing (1/1)
Successfully rebased and updated refs/heads/feature.
```

```text
* d7d394a Big unfinished feature
* 4f435a7 Fix crash on empty cart
* 603bcef B: main moves on
* 7f06845 A: start
```

Only one commit was replayed, and the history no longer has the fix twice. (A merge would have kept both copies: it compares content, so the result is fine, but the log shows the change twice.)

### 8.3 stash is a commit too

`git stash` puts away uncommitted changes. Where? In commits, of course:

```bash
git status --short
git stash push -u -m "half-done app change"
git status --short
git stash list
```

```text
 M app.txt
?? new.txt
```

```text
Saved working directory and index state On main: half-done app change
```

```text
stash@{0}: On main: half-done app change
```

The working folder is clean (the third command printed nothing). The stash is a special ref, `refs/stash`, pointing at a commit with **three parents**:

```bash
git log --oneline --graph -4 'stash@{0}'
```

```text
*-.   01ee7fa On main: half-done app change
|\ \  
| | * b1e9ebd untracked files on main: 4f435a7 Fix crash on empty cart
| * 07055f8 index on main: 4f435a7 Fix crash on empty cart
|/  
* 4f435a7 Fix crash on empty cart
```

The stash commit holds the working-folder changes; its parents are the commit you were on (`4f435a7`), a commit with the **index** (staged changes), and, because of `-u`, one with the **untracked** files. `git stash pop` applies them and deletes the ref:

```bash
git stash pop
```

```text
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   app.txt

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	new.txt

no changes added to commit (use "git add" and/or "git commit -a")
Dropped refs/stash@{0} (42b509813cbabcb71c901a1f7df787aa9cb2d23b)
```

The dropped stash commit is now unreachable, like the deleted branch of section 7.4. If you drop a stash by mistake, the id printed in `Dropped refs/stash@{0} (...)` brings it back with `git stash apply <id>`.

## 9. bisect

### 9.1 Halving the search

A test passes on an old release and fails today, and fifteen commits lie in between. You could test each one. **`git bisect`** tests the **middle** commit instead: if the middle is good, the bug came later; if it is bad, the bug is in the first half. Each test halves the candidates, so 15 candidates need about `log2(16) = 4` tests, and 1,000 candidates need about 10.

A repository with 16 releases, where release 11 broke the tax calculation:

```bash
git log --oneline
```

```text
e9cf25c Release 16
27190a1 Release 15
12627fa Release 14
4ac6b32 Release 13
51015e8 Release 12
f576d1a Release 11
59995b4 Release 10
d167ca8 Release 9
27f4584 Release 8
0b5c82d Release 7
26720af Release 6
bc0f1ef Release 5
dc7c7a5 Release 4
114eadb Release 3
dc21eb1 Release 2
b86f7d8 Release 1
```

```bash
python3 test_price.py
```

```text
Traceback (most recent call last):
  File "/home/you/gitlab/bisect/test_price.py", line 3, in <module>
    assert total([10, 20], tax=0.5) == 45, "total with tax is wrong"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: total with tax is wrong
```

(Machine-specific: the path in the traceback.) Start the search with a bad commit (`HEAD`) and a good one (release 1):

```bash
git bisect start HEAD <id-of-release-1>
```

```text
Bisecting: 7 revisions left to test after this (roughly 3 steps)
[27f45846441427c5154368fcd091f5da49922170] Release 8
```

Git checked out release 8, in the middle. You could now test by hand and type `git bisect good` or `git bisect bad`. Better: give git a command that answers for you. **Exit code 0 means good, 1 to 127 means bad** (except 125, which means "cannot test this one, skip it"):

```bash
git bisect run python3 test_price.py
```

```text
running 'python3' 'test_price.py'
ok
Bisecting: 3 revisions left to test after this (roughly 2 steps)
[51015e8f43b6b36adbcb7ff95e3a444a08bc63f5] Release 12
running 'python3' 'test_price.py'
Traceback (most recent call last):
  File "/home/you/gitlab/bisect/test_price.py", line 3, in <module>
    assert total([10, 20], tax=0.5) == 45, "total with tax is wrong"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: total with tax is wrong
Bisecting: 1 revision left to test after this (roughly 1 step)
[59995b47cf6d09830e39703f19b553cd898c4ba8] Release 10
running 'python3' 'test_price.py'
ok
Bisecting: 0 revisions left to test after this (roughly 0 steps)
[f576d1aa54384109a99aaa6360096b9837913778] Release 11
running 'python3' 'test_price.py'
Traceback (most recent call last):
  File "/home/you/gitlab/bisect/test_price.py", line 3, in <module>
    assert total([10, 20], tax=0.5) == 45, "total with tax is wrong"
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: total with tax is wrong
f576d1aa54384109a99aaa6360096b9837913778 is the first bad commit
commit f576d1aa54384109a99aaa6360096b9837913778
Author: Practice User <practice@example.com>
Date:   Thu Jan 8 01:00:00 2026 +0000

    Release 11

 CHANGES.txt | 1 +
 price.py    | 4 ++--
 2 files changed, 3 insertions(+), 2 deletions(-)
bisect found first bad commit
```

Four test runs: releases 8 (good), 12 (bad), 10 (good), 11 (bad), and git names release 11 as **the first bad commit**, with its summary. The log of the session is a script that would replay it:

```bash
git bisect log
```

```text
# bad: [e9cf25cd7792618bf2fedad32fc1fb4bd65e2637] Release 16
# good: [b86f7d8dfac513d46bb60cd4cc70998070601c84] Release 1
git bisect start 'HEAD' 'b86f7d8dfac513d46bb60cd4cc70998070601c84'
# good: [27f45846441427c5154368fcd091f5da49922170] Release 8
git bisect good 27f45846441427c5154368fcd091f5da49922170
# bad: [51015e8f43b6b36adbcb7ff95e3a444a08bc63f5] Release 12
git bisect bad 51015e8f43b6b36adbcb7ff95e3a444a08bc63f5
# good: [59995b47cf6d09830e39703f19b553cd898c4ba8] Release 10
git bisect good 59995b47cf6d09830e39703f19b553cd898c4ba8
# bad: [f576d1aa54384109a99aaa6360096b9837913778] Release 11
git bisect bad f576d1aa54384109a99aaa6360096b9837913778
# first bad commit: [f576d1aa54384109a99aaa6360096b9837913778] Release 11
```

Always finish with `git bisect reset`, which returns HEAD to where you started:

```text
Previous HEAD position was f576d1a Release 11
Switched to branch 'main'
```

### 9.2 The same search in Python

On a straight history, bisect is binary search on a list. Keep two indexes: the last known good and the first known bad, and test the middle until they are neighbours:

```python run
def bisect_first_bad(commits, is_bad):
    """commits oldest first; commits[0] is good and commits[-1] is bad."""
    good, bad = 0, len(commits) - 1
    tested = []
    while bad - good > 1:
        middle = (good + bad) // 2
        tested.append(commits[middle])
        if is_bad(commits[middle]):
            bad = middle
        else:
            good = middle
    return commits[bad], tested


releases = [f"Release {n}" for n in range(1, 17)]
first_bad, tested = bisect_first_bad(releases, lambda c: int(c.split()[1]) >= 11)
print("tested   :", tested)
print("first bad:", first_bad)
```
```text
tested   : ['Release 8', 'Release 12', 'Release 10', 'Release 11']
first bad: Release 11
```

Exactly git's four steps, in git's order. Three assumptions are built in, and each one is a classic bug (problem p010 is about them):

- The good end and the bad end are **not tested again** (they are known).
- The loop stops when good and bad are **neighbours**; `bad - good > 1` is the condition, and `>= 1` would loop forever.
- The history is **monotonic**: once bad, always bad. If the bug comes and goes (a flaky test), bisect gives a confident wrong answer.

### 9.3 Making bisect work for you

- Keep the **test script outside the repository** (or in a path that exists in every commit you test). When bisect checks out an old commit, files added later disappear. In our demo the test existed from release 1, so this did not bite.
- A commit that cannot be tested (it does not build) should make the script exit **125**: bisect skips it.
- Run Python tests with **`python3 -B`** (or `PYTHONDONTWRITEBYTECODE=1`) during bisect. Python reuses a cached `.pyc` file when the source file's size and modification time look unchanged, and checkouts in quick succession can produce exactly that: then the test runs an **old** version of the code and bisect names the wrong commit.
- Small commits make bisect precise: if the first bad commit changed 2 lines, you have found the bug. If it is a 2,000-line commit, you have found only the haystack. This is one more reason to keep commits small, and one argument for a clean, linear history.

> **Visualise it** *(optional; paste into any AI chat that can draw diagrams or code a small animation. The chapter works without it.)*
> "Draw 16 boxes in a row labelled Release 1 to Release 16; Release 1 is green (good), Release 16 red (bad). Animate git bisect: a pointer tests Release 8 (turns green, everything left of it greys out), then Release 12 (turns red, everything right of it greys out), then Release 10 (green), then Release 11 (red). Between good Release 10 and bad Release 11 nothing is left, and Release 11 gets a flag 'first bad commit'. Show a counter 'tests run: 1, 2, 3, 4' and a note 'log2(16) = 4'."

> **Predict the output.** A history has 1,000 commits between a known good and a known bad commit. About how many test runs does `git bisect run` need? And what goes wrong if the test fails randomly one time in ten?

<details><summary>Answer</summary>

About **10** (`2**10 = 1024`). With a flaky test, a single wrong answer sends the search into the wrong half, and every later step stays in that half. Bisect then names a commit with full confidence, but it is the wrong one. Make the test reliable first, or run it several times per commit inside the script.

</details>

## 10. Pushing, pull requests and clean history

swe.01 section 10 walks through remotes, GitHub flow and writing a good pull request. This section adds the graph view of pushing, and the one trap of force-pushing that catches experienced people.

### 10.1 A push must be a fast-forward

A remote branch moves by the same rule as `git merge`: **a normal push is accepted only if it fast-forwards the remote branch.** We set up a "server" (a bare repository on disk) and two clones, Alice and Bob, both working on `feature`. Bob pushed a commit. Alice, who has not fetched yet, makes her own commit and pushes:

```bash
git push
```

```text
To /home/you/gitlab/remote4/server.git
 ! [rejected]        feature -> feature (fetch first)
error: failed to push some refs to '/home/you/gitlab/remote4/server.git'
hint: Updates were rejected because the remote contains work that you do not
hint: have locally. This is usually caused by another repository pushing to
hint: the same ref. If you want to integrate the remote changes, use
hint: 'git pull' before pushing again.
hint: See the 'Note about fast-forwards' in 'git push --help' for details.
```

The server's `feature` has Bob's commit, which Alice's branch does not contain: her branch is not a descendant of the server's, so the push would throw Bob's commit away. Git refuses. Alice brings in Bob's work, by rebasing her (unpushed) commit on top of it, and pushes again:

```bash
git pull --rebase
git log --oneline --graph --all
git push
```

```text
From /home/you/gitlab/remote4/server
   470bfac..b26bb00  feature    -> origin/feature
Rebasing (1/1)
Successfully rebased and updated refs/heads/feature.
```

```text
* 4dbb72c Feature: second step
* b26bb00 Feature: Bob adds a test
* 470bfac Feature: first try
* 1f7075e A: start
```

```text
To /home/you/gitlab/remote4/server.git
   b26bb00..4dbb72c  feature -> feature
```

Rebasing was safe here: the replayed commit was Alice's own and had never been pushed.

### 10.2 force-with-lease

Sometimes you do want to replace a remote branch: you tidied your own pull request with an interactive rebase, and the old commits on the server must go. `git push --force` replaces the branch **whatever** is there. `git push --force-with-lease` is the careful version: it replaces the branch **only if the server still has what you last saw** (your remote-tracking branch, `origin/feature`).

Alice amends her pushed commit. Meanwhile Bob pushed another commit. Alice has not fetched:

```bash
git push --force-with-lease
```

```text
To /home/you/gitlab/remote4/server.git
 ! [rejected]        feature -> feature (stale info)
error: failed to push some refs to '/home/you/gitlab/remote4/server.git'
```

`stale info`: the server's `feature` is not what Alice's `origin/feature` says, so the lease fails, and Bob's commit is safe.

### 10.3 The trap: fetch, then force

Now Alice runs `git fetch` (or her editor does it in the background, which many do). Her `origin/feature` now includes Bob's new commit:

```bash
git fetch
git log --oneline --graph --all
```

```text
* e90443f Feature: second step, cleaned up
| * 5ffcf94 Feature: Bob adds another test
| * 4dbb72c Feature: second step
|/  
* b26bb00 Feature: Bob adds a test
* 470bfac Feature: first try
* 1f7075e A: start
```

The lease compares the server with `origin/feature`, and they now agree, so a plain `--force-with-lease` **succeeds**, even though Alice never looked at Bob's commit. Git has a second check for this, `--force-if-includes`: it also requires that what you are overwriting is included in your local work (checked with your reflog):

```bash
git push --force-with-lease --force-if-includes
```

```text
To /home/you/gitlab/remote4/server.git
 ! [rejected]        feature -> feature (remote ref updated since checkout)
error: failed to push some refs to '/home/you/gitlab/remote4/server.git'
hint: Updates were rejected because the tip of the remote-tracking branch has
hint: been updated since the last checkout. If you want to integrate the
hint: remote changes, use 'git pull' before pushing again.
hint: See the 'Note about fast-forwards' in 'git push --help' for details.
```

Rejected, correctly. Here is what the plain lease does:

```bash
git push --force-with-lease
git --git-dir=../server.git log --oneline feature
```

```text
To /home/you/gitlab/remote4/server.git
 + 5ffcf94...e90443f feature -> feature (forced update)
```

```text
e90443f Feature: second step, cleaned up
b26bb00 Feature: Bob adds a test
470bfac Feature: first try
1f7075e A: start
```

`Feature: Bob adds another test` is **gone** from the server. (Bob still has it in his clone and can push it again, but nobody was warned.) The safe habits:

- Force-push only branches that are **yours alone** (your pull-request branch), never `main`.
- Use `git push --force-with-lease --force-if-includes` (or set `push.useForceIfIncludes = true`).
- Before a force-push, look at `git log --oneline HEAD..origin/feature`: anything listed would be thrown away.

### 10.4 Clean history for a pull request

What "clean" means in practice, in graph terms:

- **One topic per branch**, started from an up-to-date `main`, so that `main..feature` is exactly the work under review.
- **Commits that each make sense** (each one builds and passes the tests): reviewers can read them one by one, and bisect can land on any of them. Use `fixup` and `--autosquash` (section 6.2) to fold "oops" commits in **before** you ask for review.
- **Bring in new `main` work** by rebasing the unshared branch, or by merging `main` into it if others share the branch.
- **How the pull request lands** is a project choice. A **merge commit** keeps every commit and the fork. **Squash merge** turns the whole branch into one commit on `main` (easy to revert, but the individual commits are lost from `main`). **Rebase merge** replays each commit onto `main` (linear, with new ids). The hosting site offers all three. Whichever the project uses, `git log --first-parent main` (section 3.6) should read like a list of finished changes.

> **Try it.** Your pull-request branch has 5 commits; three of them are `fix typo`, `oops` and `address review`. Main has moved on by 10 commits, and nobody else works on your branch. Write the commands (in words is fine) to make your branch 2 clean commits on top of the new main, and to update the pull request safely.

<details><summary>Answer</summary>

1. `git fetch` to get the new `main` (as `origin/main`).
2. `git rebase -i origin/main`: in the todo list, keep the two real commits as `pick` and mark the three small ones `fixup` (or `squash`) under the commit they belong to (move lines if needed). Resolve any conflicts commit by commit.
3. Run the tests.
4. Check what would be lost on the server: `git log --oneline HEAD..origin/<branch>` should list only your old, replaced commits.
5. `git push --force-with-lease --force-if-includes`.

A rebase is fine here because the branch is yours alone; on a shared branch, merge `main` into it instead.

</details>

## 11. Common traps

### 11.1 Rebasing shared commits

Anyone who has the old commits now has a diverged history. Rebase only your own unpushed (or unshared) work; on shared branches, merge or revert (sections 5.4, 7.3).

### 11.2 Thinking a commit is a diff

A commit stores a **snapshot** (a tree), and a diff is computed when you ask for it. This is why `cherry-pick` and `rebase` have to recompute the change and can conflict.

### 11.3 Expecting squash to remove a change

Squash merges commits; their changes all stay (section 6.1). Use `drop` or a new commit to remove a change.

### 11.4 `reset --hard` with uncommitted work

Committed work can be recovered from the reflog; uncommitted edits cannot. Run `git status` first, or `git stash` the edits.

### 11.5 Believing a deleted branch is gone

It is usually still in the reflog for 30 days (section 7.4). Do not panic, and do not run `git gc --prune=now` while you search.

### 11.6 Conflicts on lines you did not both change

Changes that overlap **or touch** conflict (section 4.1). Set `merge.conflictStyle` to `diff3` or `zdiff3`, so that you can see which side really changed what.

### 11.7 Resolving by deleting the other side

During a conflict, it is tempting to keep "my" block and delete theirs. Read the base (diff3) and keep **both** intentions where they make sense, then run the tests before you commit the merge.

### 11.8 A plain `--force`, or a lease after a fetch

Section 10.3: a fetch makes the lease agree with the server. Use `--force-if-includes`, and check `HEAD..origin/<branch>` before you force-push.

### 11.9 A flaky test in `bisect run`

One wrong answer sends bisect to the wrong half, and it still reports a commit (section 9.2). Make the test deterministic, and exit 125 for commits that cannot be tested.

### 11.10 Detached HEAD commits

Commits made on a detached HEAD belong to no branch. Before you switch away, `git switch -c <name>` to keep them; afterwards, find them in the reflog.

## 12. Project: a mini Git

**Goal.** Put the chapter together in one class that does git's moves on an in-memory graph: `commit`, `branch`, `checkout`, `merge` (fast-forward, three-way, or conflict), `reset_hard`, `log` and `reflog`. Each commit stores a full **snapshot** (a dict of file name to text), like git's tree. The class reuses `ancestors`, `merge_bases` and `three_way_merge` from the sections above.

```python run
class MiniGit:
    def __init__(self):
        self.commits = {}            # id -> {"parents": [...], "files": {...}, "message": str}
        self.branches = {}           # name -> commit id
        self.head = "main"           # a branch name, or a commit id when detached
        self.reflog = []             # (commit id, what happened), newest last
        self.counter = 0

    # --- pointers -------------------------------------------------------
    def current(self):
        """The commit HEAD resolves to, or None in an empty repository."""
        return self.branches.get(self.head, self.head if self.head in self.commits else None)

    def graph(self):
        return {cid: c["parents"] for cid, c in self.commits.items()}

    def _move_head(self, commit_id, why):
        if self.head in self.branches or self.head not in self.commits:
            self.branches[self.head] = commit_id      # move the branch HEAD names
        else:
            self.head = commit_id                     # detached: move HEAD itself
        self.reflog.append((commit_id, why))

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
        self.branches[name] = self.current()

    def checkout(self, name):
        self.head = name
        self.reflog.append((self.current(), f"checkout: moving to {name}"))

    def reset_hard(self, target):
        target = self.branches.get(target, target)
        self._move_head(target, f"reset: moving to {target}")

    # --- merging ----------------------------------------------------------
    def merge(self, name):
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
        """Every commit reachable from HEAD, newest first (by creation order)."""
        reach = ancestors(self.graph(), self.current())
        return [f"{cid} {self.commits[cid]['message']}"
                for cid in sorted(reach, key=lambda c: int(c[1:]), reverse=True)]


print([name for name in vars(MiniGit) if not name.startswith("__")])
```
```text
['current', 'graph', '_move_head', '_new_commit', 'commit', 'branch', 'checkout', 'reset_hard', 'merge', 'log']
```

The last line only lists the methods, to check that the class is complete. Now the story of sections 3 and 7, told to MiniGit:

```python run
repo = MiniGit()
repo.commit("A: start", {"app.txt": "line A"})
repo.commit("B: menu", {"app.txt": "line A\nline B"})
repo.branch("topic")
repo.checkout("topic")
repo.commit("E: topic work", {"topic.txt": "topic 1"})
repo.checkout("main")
repo.commit("F: fix on main", {"app.txt": "line A\nline B\nline F"})
print(repo.merge("topic"))
print("\n".join(repo.log()))
print("parents of", repo.current(), "=", repo.commits[repo.current()]["parents"])
print(repo.commits[repo.current()]["files"])
print()
repo.branch("ff")
repo.checkout("ff")
repo.commit("G: more", {"topic.txt": "topic 1\ntopic 2"})
repo.checkout("main")
print(repo.merge("ff"))
print("main is now", repo.branches["main"])
print()
repo.reset_hard("c1")
print("after reset:", repo.log())
repo.reset_hard(repo.reflog[-2][0])            # like reset --hard HEAD@{1}
print("rescued    :", repo.log()[0])
for cid, why in repo.reflog[-4:]:
    print(" ", cid, why)
```
```text
Merge made by three-way merge
c5 Merge branch 'topic'
c4 F: fix on main
c3 E: topic work
c2 B: menu
c1 A: start
parents of c5 = ['c4', 'c3']
{'app.txt': 'line A\nline B\nline F', 'topic.txt': 'topic 1'}

Fast-forward
main is now c6

after reset: ['c1 A: start']
rescued    : c6 G: more
  c5 checkout: moving to main
  c6 merge ff: Fast-forward
  c1 reset: moving to c1
  c6 reset: moving to c6
```

Read the result against the sections:

- The merge of `topic` into `main` was a three-way merge: `c5` has two parents (`c4`, first, the branch we were on; then `c3`) and both files.
- `ff` started from `main`, so merging it was a fast-forward: `main` just moved to `c6`, and no commit was created.
- `reset_hard("c1")` moved `main` back to the first commit. The reflog still knew `c6`, and one more reset brought it back, exactly as in section 7.2.

A conflict, the case of section 4:

```python run
repo = MiniGit()
repo.commit("base item", {"item.txt": "title: Shop\nprice: 10\ncolour: red\nsize: M"})
repo.branch("sale")
repo.checkout("sale")
repo.commit("sale: cheaper, size L", {"item.txt": "title: Shop\nprice: 8\ncolour: red\nsize: L"})
repo.checkout("main")
repo.commit("main: dearer, new title",
            {"item.txt": "title: Corner Shop\nprice: 12\ncolour: red\nsize: M"})
print(repo.merge("sale"))
print("main still at", repo.current(), "-", len(repo.commits), "commits")
```
```text
CONFLICT in item.txt: fix them, then commit
main still at c3 - 3 commits
```

MiniGit reports the conflict and makes no commit, like git's `Automatic merge failed`. What MiniGit does **not** do, and git does: keep the conflicted file and the three stages for you to resolve, hash its objects, store real trees, detect renames, rebase, or talk to a remote. Problem p016 asks you to build it with conflict handling and a full test suite of the graph after each step. Before you start, hand-trace each scenario on paper: draw the graph, move the pointers, then compare.

> **Try it.** Add a method `rebase(self, onto)` to MiniGit that replays the commits of the current branch that `onto` does not have (the range `onto..HEAD`) on top of `onto`, oldest first, creating **new** ids, and then moves the branch. Which helper from this chapter computes the list of commits to replay?

<details><summary>Answer</summary>

`rebase_plan` from section 5.3 (with `self.graph()` and a patch dictionary, or without the skip step): it returns the commits of `ancestors(tip) - ancestors(onto)` oldest first. For each one, compute its change against its parent (the files that differ), apply that change to the files of the new parent, and make a commit with `_new_commit([new_parent], files, message)`. When all are replayed, `_move_head(last_new_id, "rebase (finish)")`. The old commits stay in `self.commits` and in the reflog, unreachable from the branch, as in section 5.2.

</details>

## Summary

- Git stores **objects** named by the SHA-1 of their content: **blobs** (file bytes), **trees** (names and modes), **commits** (a tree, parents, author, message). Same content, same id; change anything, and every commit after it gets a new id.
- The **commit graph** is a DAG: each commit points to its parents (a merge has two, the first is the branch you were on). A branch is a **file containing an id**; HEAD names the current branch (or holds an id when **detached**). Committing moves the branch that HEAD names.
- **Ancestors** are everything reachable by parent arrows. `X..Y` = ancestors(Y) − ancestors(X); `X...Y` = the symmetric difference.
- Merging Y into X **fast-forwards** when X is an ancestor of Y. Otherwise git finds the **merge base** (nearest common ancestor) and does a **three-way merge**; changes that **overlap or touch** conflict.
- During a conflict, stages 1, 2, 3 (base, ours, theirs) are in the index. Use `merge.conflictStyle = diff3` or `zdiff3` to see the base. Resolve, `git add`, commit; or `git merge --abort`.
- **Rebase** replays commits as **new** commits on a new base and skips changes already there (patch ids). Do not rebase commits others have. **Interactive rebase** edits the plan: `pick`, `squash`/`fixup` (combine changes; nothing is removed), `drop`, `reword`; `--fixup` plus `--autosquash` automate the common case.
- `reset --soft`/`--mixed`/`--hard` move the branch, then reset the index, then the working folder. Only `--hard` destroys (uncommitted) work. On shared history, **revert** instead.
- The **reflog** records every move of HEAD and branches (local, 90/30 days). Deleted branches and reset-away commits come back with `git branch name <id>` or `reset --hard HEAD@{n}`. `gc` removes only objects unreachable from refs **and** reflogs.
- **cherry-pick** copies one commit (new id); `-x` records the source. **stash** stores changes as commits under `refs/stash`.
- **bisect** binary-searches history: `git bisect run <script>` with exit 0 = good, 1-127 = bad, 125 = skip. About log2(n) steps; needs a reliable test.
- A normal push must **fast-forward** the remote branch. `--force-with-lease` protects only against what you have not fetched; add `--force-if-includes`, and force-push only your own branches.

## Checklist

Tick each one only when you can do it **without looking**.

- [ ] I can name git's three main object types and say what each holds and points to.
- [ ] I can explain why changing an old commit changes the id of every later commit.
- [ ] I can say what is inside `.git/HEAD` and `.git/refs/heads/main`, and what happens to them on a commit.
- [ ] I can compute `X..Y` and the merge base of two commits on a drawn graph.
- [ ] I can say when a merge fast-forwards, and what a merge commit's two parents are.
- [ ] I can predict which changes in a three-way merge conflict, including neighbouring lines.
- [ ] I can read conflict markers, including the diff3 base section, and finish a merge.
- [ ] I can draw the graph before and after a rebase, and explain why the ids change.
- [ ] I can edit an interactive-rebase todo list to squash, drop and reorder commits, and use `--fixup` with `--autosquash`.
- [ ] I can say what `reset --soft`, `--mixed` and `--hard` each change, and which one can lose work.
- [ ] I can recover a deleted branch with the reflog.
- [ ] I can run `git bisect run` with a test script and explain its exit codes.
- [ ] I can explain when `--force-with-lease` still deletes someone's commit, and how to prevent it.

## Further reading

- *Pro Git* by Scott Chacon and Ben Straub (free at git-scm.com/book): chapter 3 (branching), chapter 7 (tools: reset demystified, rerere, bisect) and chapter 10 (git internals: objects, refs, packfiles).
- The git manual pages, which match your installed version: `git help merge` (fast-forward, strategies), `git help rebase` (the todo commands, `--autosquash`), `git help reset`, `git help bisect`, `git help push` (`--force-with-lease`, `--force-if-includes`), `git help gitglossary` (ancestor, reachable, merge base).
- swe.01 in this course: the step-by-step workflow (first repository, branches, conflicts, rebase, stash, undo, remotes and pull requests). core.01 section 7: git basics.
- core.26 (pre-commit: hooks that run before each commit) and core.29 (checks that run on every push in CI).
