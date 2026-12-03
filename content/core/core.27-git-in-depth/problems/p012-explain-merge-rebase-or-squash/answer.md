**Situation 1: interactive rebase.** Riya's branch is hers alone, so she may rewrite it. `git rebase -i main`
replays her commits on top of the new `main` (oldest first, as **copies with new ids**, because each copy has a new
parent), and in the todo list she marks `WIP`, `oops` and `fix typo` as `fixup` or `squash` under the commits they
belong to. Squash **combines** changes; it does not remove them. The result is a few clean commits on top of `main`,
easy to review and to bisect. Because she already pushed the old version for the pull request, she updates it with
`git push --force-with-lease --force-if-includes`, after checking `git log HEAD..origin/<branch>`.

**Situation 2: merge.** The branch is shared. Merging `main` into `feature/search` adds one merge commit (first
parent: the branch, second parent: `main`) and changes **no existing commit**, so Meera can simply pull. Arjun's
plan is the dangerous one.

**Why rewriting shared history is dangerous.** A rebase does not move commits; it creates new ones with new ids and
leaves the old ones behind. Meera still has the old commits. When she pulls, git sees two different histories that
contain the same changes: she gets duplicated commits, conflicts that were already solved, and a messy merge. And a
force-push **replaces** the server's branch with Arjun's version: any commit Meera pushed in the meantime, that Arjun
never fetched, disappears from the server (a plain `--force` does not even check; `--force-with-lease` checks only
what Arjun has fetched, so it fails to protect after a background fetch). The golden rule: do not rebase commits
others already have.

**Situation 3: squash merge.** Squash-merging the pull request turns the whole branch into **one** new commit on
`main`, so the first-parent log has one line per pull request and the change is easy to revert as a unit. (A merge
commit with `--no-ff` gives the same first-parent view while keeping the individual commits behind the second
parent; a rebase merge would put every commit on `main` in a line.)

**Undo on a shared branch.** Use `git revert <commit>`: it adds a new commit with the opposite change and rewrites
nothing, so nobody's history breaks. `git reset` would rewrite the branch and needs a force-push, which is the same
danger as above.

**Checklist: your answer should mention**
- [ ] ★ Rebase creates copies with new ids (new parent, new id); the old commits stay behind
- [ ] ★ Rewriting commits others have causes duplicates and re-solved conflicts for them, and a force-push can delete their pushed work on the server
- [ ] Private branch: interactive rebase with fixup/squash before the pull request (squash combines, it does not remove)
- [ ] Shared branch: merge `main` in, which changes no existing commit
- [ ] Squash merge gives one commit per pull request on `main` (one line in `--first-parent`)
- [ ] Undo on shared history with `git revert`, not `reset` plus force-push

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
