# Lab: rescue a deleted branch, then bisect

**Goal.** In a scratch repository, delete an unmerged branch on purpose and bring it back from the reflog; then let
`git bisect run` find the commit that broke a test.

This is a **lab**: it needs the real `git` program, so no automatic test can check it. You check yourself against
the list in the model answer. Paste only output that you really captured.

**Source.** Work in a **new folder outside this course's folders**. The test script lives **next to** the
repository, not inside it (chapter section 9.3). Use a made-up identity local to this repository:

```bash
mkdir -p ~/gitlab/rescue && cd ~/gitlab/rescue
cat > test_price.py <<'PY'
import sys

sys.path.insert(0, ".")
from price import total

assert total([10, 20], tax=0.5) == 45, "total with tax is wrong"
print("ok")
PY
mkdir shop && cd shop
git init -b main
git config user.name "Practice User"
git config user.email practice@example.com
for n in 1 2 3 4 5 6 7 8; do
  if [ $n -ge 6 ]; then body='sum(prices) + tax'; else body='sum(prices) * (1 + tax)'; fi
  printf 'def total(prices, tax):\n    return %s\n' "$body" > price.py
  echo "release $n" >> CHANGES.txt
  git add price.py CHANGES.txt
  git commit -q -m "Release $n"
done
git log --oneline
```

(On Windows, run this in Git Bash.) You now have eight commits, `Release 1` to `Release 8`, on `main`.

**Task, part 1: rescue.**

1. `git switch -c experiment`, then make two commits on it (for example create `idea.txt`, commit
   `"experiment: a bold idea"`, add a line, commit `"experiment: even bolder"`). Then `git switch main`.
2. `git branch -d experiment`. Read the refusal. Then `git branch -D experiment` and note the id it prints.
3. `git reflog -4`. Which entry is the last commit made on `experiment`?
4. Recreate the branch from that entry (`git branch experiment 'HEAD@{1}'`, or with the id from step 2) and check
   it with `git log --oneline -3 experiment`.

**Task, part 2: bisect.**

5. Run `python3 -B ../test_price.py` on `main`: it fails. (`-B` stops Python from writing `__pycache__`; the
   mistakes file shows how a stale cache once fooled bisect.)
6. Start with a bad and a good commit: `git bisect start HEAD <id of Release 1>`. (`git rev-list --max-parents=0
   HEAD` prints the id of the first commit.)
7. `git bisect run python3 -B ../test_price.py`. Count the test runs and note the first bad commit.
8. `git bisect reset`.

**What to write in `answer.md`.** (1) The command that recovered the branch and how you knew which reflog entry to
use, (2) why `-d` refused and `-D` did not, (3) which release bisect named and how many test runs it needed,
(4) why the test script must be outside the repository (or present in every commit), and (5) the exit codes
`git bisect run` understands. Describe ids in words ("the id printed by `-D`"): they are machine-specific.
