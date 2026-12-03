**Part 1: rescue.** `git branch -d experiment` refuses because the branch has commits that no other branch
contains; git prints the same text as in the chapter (section 7.4):

```text
error: the branch 'experiment' is not fully merged
hint: If you are sure you want to delete it, run 'git branch -D experiment'
```

(The last hint line depends on your git version.) `-D` forces the deletion and prints
`Deleted branch experiment (was <id>)`: the id of the branch's last commit. The commits themselves are not deleted,
only the name. `git reflog -4` shows, newest first, the checkout back to `main` (`HEAD@{0}`), then the two
experiment commits (`HEAD@{1}` is `commit: experiment: even bolder`, the last one), then the checkout to
`experiment`. The recovery:

```bash
git branch experiment 'HEAD@{1}'
git log --oneline -3 experiment
```

The log shows `experiment: even bolder`, `experiment: a bold idea` and `Release 8`, newest first: the branch is
back with both commits. Using the id printed by `-D` (`git branch experiment <id>`) works the same way.

**Part 2: bisect.** Bisect names **`Release 6`** as the first bad commit (`<id> is the first bad commit`, followed
by the commit's details and `bisect found first bad commit`). With a good `Release 1` and a bad `Release 8` there are
six candidates (`Release 2` to `Release 7`), so about `log2(8) = 3` test runs are needed. (Measured in an earlier
test run of this lab: git tested `Release 4` (ok), `Release 6` (bad), `Release 5` (ok), three runs. Your order may
differ only if your history differs.) `git bisect reset` returns to `main`.

**Why the script lives outside.** Bisect checks out old commits. A file that is tracked only in later commits
disappears in older ones, and the test would fail for the wrong reason. A script outside the repository (or one
present in every commit) is the same in every step. Python's import cache is a second trap of the same kind: a
stale `__pycache__` can make Python run old bytecode for a changed file (the `-B` flag avoids it).

**Exit codes.** `0` = good, `1` to `127` = bad, except `125` = "cannot test this commit, skip it". (Values above 127
stop the bisect.) A failing `assert` exits with `1`, which counts as bad.

**Self-check list.** You are done when all of these are true:

- [ ] The repository is outside the course folders and uses the local identity `Practice User`
- [ ] `git branch -d` refused and `git branch -D` printed the id of the branch's last commit
- [ ] You found that commit in `git reflog`, recreated the branch, and `git log --oneline -3 experiment` shows both experiment commits
- [ ] `git bisect run` ended with `... is the first bad commit` naming `Release 6`, after about three test runs
- [ ] You ran `git bisect reset` afterwards and are back on `main`

**Checklist: your answer should mention**
- [ ] ★ Recover with `git branch experiment 'HEAD@{1}'` (or the id printed by `-D`): the commits were still there, only the name was gone
- [ ] ★ Bisect named `Release 6`, in about three runs (log2 of the candidates)
- [ ] `-d` refuses an unmerged branch; `-D` forces it
- [ ] The test script must exist in every tested commit, so keep it outside the repository
- [ ] Exit codes: 0 good, 1-127 bad, 125 skip

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
