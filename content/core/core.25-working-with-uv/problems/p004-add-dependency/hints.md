## Hint 1

You need to answer one question about every entry already in the list: "does it have the same
normalised name as the new spec?" Which function from the starter gives you the name? And how do you
build a new list without touching the old one?

## Hint 2

```
new_name = requirement_name(spec)
result = [each old for old in deps if requirement_name(old) != new_name]   # drop the old entry
result.append(spec)                                                       # add the new one
result.sort(key = requirement_name)                                       # keep sorted by name
return result
```

The list comprehension already builds a new list, so `deps` is never changed.
