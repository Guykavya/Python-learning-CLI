## Hint 1

Do the two runs separately, each from a fresh `start()`. For the merge, the only change is one new commit with
**two** parents (ours first) and `main` moving to it. For the rebase, first find which commits are replayed (walk
back from `feature` until you reach something `main` can already reach), then create the copies in the **reverse**
of that walk, each with the previous copy (or `E`) as its only parent.

## Hint 2

```
merge:  new key M with parents [E, D]; main = M; feature stays D
        printed order = reverse of keys A B C D E M
        first parents of M: M -> E -> B -> A
rebase: walk D (not on main), C (not on main), B (on main: stop)   replay = [D, C]
        copies made in order C' (parent E), then D' (parent C')
        feature = main = D'     printed order = reverse of A B C D E C' D'
        first parents of D': D' -> C' -> E -> B -> A
        old D is not an ancestor of D'
```
