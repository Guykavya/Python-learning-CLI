## Hint 1

Which commits do you know for sure are ancestors at the start? (Only `tip`.) For each commit you find, its parents
are ancestors too. How do you remember which commits you still have to look at, and which ones you have already
seen, so that a commit reached by two paths is handled once?

## Hint 2

```
seen = empty set
to_visit = [tip]
while to_visit is not empty:
    commit = take one from to_visit
    if commit not in seen:
        add commit to seen
        add all parents of commit to to_visit
return seen
```
