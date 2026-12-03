# Explain: merge, rebase or squash

Three situations from one team's week:

1. Riya has a private branch with 6 commits, including `WIP`, `oops` and `fix typo`. Nobody else has it. `main` has
   moved on by 4 commits, and she wants to open a pull request.
2. Arjun and Meera both push to the shared branch `feature/search`. Arjun wants the latest `main` in it, and
   suggests `git rebase main` followed by `git push --force`.
3. The pull request of situation 1 is approved. The project wants `git log --first-parent main` to read as "one line
   per merged pull request".

Write in `answer.md` (8 to 12 sentences, in your own words):

1. For each situation, which tool fits (merge, rebase, interactive rebase with squash/fixup, or squash merge), and
   **why**, in graph terms (what happens to the commits and their ids)?
2. Why is rebasing (or any history rewrite) of commits that **others already have** dangerous? Say what happens on
   their side, and what can happen on the server with a force-push.
3. Name one safe way to undo a bad commit that is already on a shared branch.

Use the chapter (sections 3.6, 5.1, 5.4, 6.1, 7.3 and 10.1-10.4) to check yourself. Then compare with the model
answer and rate yourself.

**Example** of the level of detail wanted (for a different question): "A fast-forward creates no commit: `main`
just moves to the tip of `feature`, because `main` was an ancestor of it."
