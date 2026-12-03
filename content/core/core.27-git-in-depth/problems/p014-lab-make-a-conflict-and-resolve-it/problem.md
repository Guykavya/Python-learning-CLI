# Lab: make a conflict and resolve it

**Goal.** Create a real merge conflict in a scratch repository, read the markers and the three index stages,
resolve it by hand, and finish the merge.

This is a **lab**: it needs the real `git` program, so no automatic test can check it. You check yourself against
the list in the model answer.

**Source.** Work in a **new folder outside this course's folders** (for example `~/gitlab/conflict`), never inside
the course repository. Use a **made-up identity that is local to this one repository**, so that nothing personal
ends up in the commits you paste:

```bash
mkdir -p ~/gitlab/conflict && cd ~/gitlab/conflict
git init -b main
git config user.name "Practice User"
git config user.email practice@example.com
```

(Without `--global`, these settings are stored in this repository's `.git/config` only. `git init -b` needs git
2.28 or newer; with an older git, run `git init` and then `git switch -c main`.)

**Task.**

1. Make the base commit, then one commit on each of two branches (the chapter's `item.txt`, section 4.1):

   ```bash
   printf 'title: Shop\nprice: 10\ncolour: red\nsize: M\n' > item.txt
   git add item.txt
   git commit -m "base item"
   git switch -c sale
   printf 'title: Shop\nprice: 8\ncolour: red\nsize: L\n' > item.txt
   git commit -am "sale: cheaper, size L"
   git switch main
   printf 'title: Corner Shop\nprice: 12\ncolour: red\nsize: M\n' > item.txt
   git commit -am "main: dearer, new title"
   ```

2. **Before** merging, predict for each of the four lines whether it will be merged cleanly or end up in the
   conflict. Then run `git merge sale -m "merge sale"` and `git status`.
3. Run `cat item.txt`. Which lines are between `<<<<<<< HEAD` and `=======`, which between `=======` and
   `>>>>>>> sale`, and which are outside? Why is the title inside the conflict although only `main` changed it?
4. Run `git ls-files -s item.txt`. What do the numbers 1, 2 and 3 in the third column mean?
5. Resolve: keep the new title, a price of `9`, and the size from `sale`. Write the file with your editor (or
   `printf`), check that **no marker line is left**, then `git add item.txt` and `git commit --no-edit`.
6. Run `git log --oneline --graph` and `git log -1 --format=%P`.

**What to write in `answer.md`.** (1) Your prediction from step 2 and whether it was right, (2) the conflict block
from step 3 and your explanation of the title, (3) what stages 1, 2 and 3 are, (4) your final `item.txt`, and
(5) the shape of the final history **in words** (how many commits, which one has two parents, which lines fork).
Do not paste anything with your real name or e-mail in it.
