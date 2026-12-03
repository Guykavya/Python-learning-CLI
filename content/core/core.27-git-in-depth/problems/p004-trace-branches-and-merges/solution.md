## Approach

Follow the pointers one command at a time.

```text
command                    new commit         pointers after it
commit "start"             c1 []              main=c1
commit "menu"              c2 [c1]            main=c2
branch feature                                feature=c2
checkout feature                              head=feature
commit "form"              c3 [c2]            feature=c3
commit "validate"          c4 [c3]            feature=c4
checkout main                                 head=main (main=c2)
merge feature              (c2 is an ancestor of c4: Fast-forward)   main=c4
branch fix, checkout fix                      fix=c4, head=fix
commit "fix typo"          c5 [c4]            fix=c5
checkout main, commit "footer"  c6 [c4]       main=c6
merge fix                  c7 [c6, c5]        main=c7   (diverged: Merge made)
merge feature              (c4 is an ancestor of c7: Already up to date.)
```

The full log is every commit reachable from `c7`, sorted by number, newest first: all seven. The first-parent log
goes `c7 -> c6 -> c4 -> c3 -> c2 -> c1`: `c5` is only reachable through the **second** parent of `c7`, so it is
missing, exactly like `E` in chapter section 3.6. The fast-forward left no trace in the graph: `form` and
`validate` look as if they were made on `main`.

## Code

Nothing to write for a trace. Run the program afterwards to check yourself.

## Complexity

Each merge walks the ancestors once: O(V + E) per merge.

## Another way

Run the same story in a real scratch repository (outside the course folders) with `git switch -c`, `git commit
--allow-empty -m ...` and `git merge`, then compare `git log --oneline --graph` and `git log --oneline
--first-parent` with your answer. The ids differ, the shape is the same.
