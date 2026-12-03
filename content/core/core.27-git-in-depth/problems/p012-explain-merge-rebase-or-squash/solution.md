## Approach

Sort the tools by one property: **do they create new ids for existing work?** Merge does not (it adds one commit
and leaves the rest alone); rebase, interactive rebase and squash merge do (they make new commits that replace or
summarise old ones). New ids are harmless on work nobody else has, and harmful on work others already built on.
Then match each situation: private and messy, shared, or the final landing on `main`.

## Code

No code for this problem. The model answer is in `answer.md`. The key commands:

```bash
git rebase -i main                                 # situation 1, then fixup/squash in the todo list
git push --force-with-lease --force-if-includes    # update your own pull-request branch
git merge main                                     # situation 2, on the shared branch
git revert <commit>                                # undo on shared history
```

## Complexity

Not applicable.

## Another way

Some teams never rebase and always merge (`git log --first-parent` gives the clean view anyway); others rebase
private branches and require a linear `main`. Both work, as long as nobody rewrites commits that others have. Write
the rule into the contributing guide so that the team agrees on it.
