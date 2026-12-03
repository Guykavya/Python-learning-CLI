## Hint 1

A branch is only a name for a commit id (chapter section 2.1). Deleting the name does not delete the commits; you
need the id back. Where did git show it to you? (Twice: once when `-D` deleted it, and in the list of places HEAD
has been.) For bisect, the only job is to give git a command whose **exit code** says good or bad.

## Hint 2

```
git branch -D experiment          -> "Deleted branch experiment (was <id>)"
git reflog -4                     -> HEAD@{1}: commit: experiment: even bolder
git branch experiment 'HEAD@{1}'
git log --oneline -3 experiment

git bisect start HEAD $(git rev-list --max-parents=0 HEAD)
git bisect run python3 -B ../test_price.py      -> "<id> is the first bad commit"
git bisect reset
```
