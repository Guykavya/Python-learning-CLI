**Prediction (step 2).** `colour` is unchanged on both sides and `size` was changed only by `sale`, so both merge
cleanly (`size: L`). `price` was changed by both sides differently: a conflict. The `title` was changed only by
`main`, but our change covers lines 1-2 (`title` and `price`) and overlaps their change of line 2, so git treats the
region as one conflict and the title is inside it too (chapter section 4.1). If you predicted the title would merge
cleanly, that is the lesson of this lab.

**The merge (step 2).** Git prints (as in the chapter):

```text
Auto-merging item.txt
CONFLICT (content): Merge conflict in item.txt
Automatic merge failed; fix conflicts and then commit the result.
```

and `git status` lists `item.txt` under `Unmerged paths` as `both modified`.

**The file (step 3).**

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

Our side (`HEAD`, the branch we are on, `main`) is the upper half; their side (`sale`) the lower half; `colour` and
`size: L` are outside, already merged. (If your global git config sets `merge.conflictStyle = diff3` or `zdiff3`,
you also see a `|||||||` section with the base lines `title: Shop` and `price: 10`.)

**The stages (step 4).** Three lines for `item.txt`: stage 1 is the **base** version (the merge base, `base item`),
stage 2 is **ours** (`main`), stage 3 is **theirs** (`sale`). The ids in the second column are machine-independent
here (they depend only on the file content), but trust your own output.

**The final file (step 5).**

```text
title: Corner Shop
price: 9
colour: red
size: L
```

**The history (step 6).** Four commits. `base item` at the bottom; two lines fork from it, `main: dearer, new title`
on the left and `sale: cheaper, size L` on the right; they join in `merge sale` at the top, which is the only commit
with **two** parents (`git log -1 --format=%P` prints two ids: first `main`'s commit, then `sale`'s). The ids are
machine-specific.

**Self-check list.** You are done when all of these are true:

- [ ] The repository is outside the course folders and uses the local identity `Practice User`
- [ ] `git merge` stopped with `CONFLICT (content): Merge conflict in item.txt`
- [ ] You can say why the title is inside the conflict (the two regions overlap)
- [ ] `git ls-files -s item.txt` showed stages 1, 2 and 3 before you resolved, and only stage 0 after `git add`
- [ ] The final file has no `<<<<<<<`, `=======` or `>>>>>>>` line
- [ ] `git log --oneline --graph` shows a fork that joins in `merge sale`, with two parents

**Checklist: your answer should mention**
- [ ] ★ The conflict block: ours (`HEAD`) above `=======`, theirs (`sale`) below, `colour` and `size: L` outside
- [ ] ★ The title is in the conflict because our changed region overlaps theirs, not because both changed the title
- [ ] Stages 1, 2, 3 = base, ours, theirs
- [ ] The final file: `Corner Shop`, price 9, `size: L`, no markers, then `git add` and `git commit`
- [ ] The history shape: four commits, a fork from `base item`, joined by a merge commit with two parents

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
