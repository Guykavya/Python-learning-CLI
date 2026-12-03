## Hint 1

Before the merge, write the base, ours and theirs side by side, one row per line, and use the table of chapter
section 3.5. Then remember that git compares **regions**: which lines does our change cover, and which does theirs?
When the merge stops, the file and `git status` tell you everything; `git merge --abort` takes you back if you want
to start over.

## Hint 2

```
git merge sale -m "merge sale"        -> CONFLICT in item.txt
cat item.txt                          -> markers around title + price
git ls-files -s item.txt              -> stages 1 (base), 2 (ours), 3 (theirs)
(edit item.txt: Corner Shop, price 9, colour red, size L; delete every marker line)
git add item.txt
git commit --no-edit
git log --oneline --graph             -> fork joined by "merge sale"
```
