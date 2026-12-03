# Problem plan: core.27 Git in depth (16 problems)

Status: PLAN (2026-12-03). Chapter not written. Function style. Ids `core.27.p001` … `p016`.

Rules for this module:
- Tests model Git in pure Python: a commit graph is a dict `{commit_id: [parent_ids]}` (first parent first); refs are a dict `{name: commit_id}`. Tests never run git (R2).
- Hand-trace every test that walks through steps (CLAUDE.md, core.04.p058 lesson).
- Exactly one each of `assessment`: p004 trace, p010 fix, p012 explain, p016 build. LABs have none.
- The chapter runs real git in a scratch repo (never inside this repo) and pastes real output; labels hashes and dates as machine-specific.
- Do not repeat core.01 git basics or swe.01's workflow summary; link to both.

Chapter outline: 1 The graph model (commits, parents, HEAD) · 2 Branches are pointers · 3 Fast-forward and three-way merge · 4 Conflicts and markers · 5 Rebase vs merge · 6 Interactive rebase and squash · 7 reset, revert and the reflog · 8 stash and cherry-pick · 9 bisect · 10 Pull-request workflow and clean history · 11 Common traps · 12 Project: a mini Git · Summary, Checklist, Further reading.

| # | Title | Tier | Kind | Idea / what the tests check | Ch. |
|---|---|---|---|---|---|
| 1 | Ancestors of a commit | drill | code | `ancestors(graph, tip)` returns the set including the tip; handles merge commits (two parents) and shared history. | 1 |
| 2 | Find the merge base | drill | code | `merge_base(graph, a, b)` returns the nearest common ancestor (ties: the latest in a given order); tests: linear, forked, criss-cross returns one valid answer. | 3 |
| 3 | Can it fast-forward? | drill | code | `is_fast_forward(graph, current, other)` true when current is an ancestor of other; also when equal. | 3 |
| 4 | Trace: branches and merges | drill | trace | Predict the `log` lines printed by a given `MiniGit` sequence (commit, branch, checkout, merge); exact output verified by running. | 2-3 |
| 5 | What would be pushed? | drill | code | `commits_to_push(graph, local, remote)` = ancestors(local) − ancestors(remote), in newest-first order. | 1 |
| 6 | Merge three versions of a file | applied | code | `three_way_merge(base, ours, theirs)` on line lists: non-overlapping edits merge, same edit on both sides is not a conflict, overlapping edits give conflict markers. | 4 |
| 7 | Read conflict markers | applied | code | `parse_conflicts(text)` returns the list of `(ours, theirs)` blocks and the text outside them; `resolve(text, "ours"/"theirs"/"both")`. | 4 |
| 8 | Plan a rebase | applied | code | `rebase_plan(graph, branch_tip, onto)` returns commits to replay oldest-first, skipping commits already in `onto`. | 5 |
| 9 | Trace: merge vs rebase history | applied | trace | Predict the graph-shaped output of the same work done by merge and by rebase on two simulation runs. | 5 |
| 10 | Fix: bisect finds the wrong commit | applied | fix | Buggy `bisect_first_bad(commits, is_bad)` with off-by-one and an assumption error; learner fixes (three specific bugs). | 9 |
| 11 | What can git delete? | deep | code | `unreachable(graph, refs, reflog)` returns commits garbage collection may remove (not reachable from refs or reflog entries). | 7 |
| 12 | Explain: merge, rebase or squash | deep | explain | When to use each and why rewriting shared history is dangerous; rubric block at the end of `answer.md`. | 5-6 |
| 13 | Run an interactive rebase todo | deep | code | `run_todo(commits, todo)` for `pick`, `reword`, `squash`, `drop`; errors for squash with nothing before it; commit messages combine. | 6 |
| 14 | LAB: make a conflict and resolve it | applied | LAB | Real, scratch repo: two branches edit the same line; merge, read markers, resolve, finish. Answer = the final file and `git log --oneline --graph` shape in words. | 4 |
| 15 | LAB: rescue a deleted branch | deep | LAB | Real: delete a branch, find it in `git reflog`, restore it; then use `git bisect run` on a given tiny test to find a bad commit. Output only if captured. | 7, 9 |
| 16 | Project: a mini Git | challenge | build | `MiniGit` with commit, branch, checkout, merge (fast-forward and three-way, conflict detection), reset --hard, log, reflog; tests check each step's graph and HEAD. | 12 |

Tier mix: drill 5 · applied 6 · deep 4 (p11, p12, p13, p15) · challenge 1. Kinds: code 10 (incl. build p016), trace 2, fix 1, explain 1, LAB 2. Only p004 carries `assessment = "trace"`.

Model: **Opus, high** (state and graph tests that must be hand-traced), then back to Sonnet.
