## Hint 1

Check the three lines one at a time against the rules in the statement. `bad` is an **index**: which index holds
the known bad commit? When `bad - good == 1`, what is `middle`, and what happens on the next round? If `is_bad`
says the middle is bad, is the first bad commit at the middle or before it, or after it?

## Hint 2

```
good, bad = 0, len(commits) - 1          # indexes of the two known ends
while bad - good > 1:                    # stop when they are neighbours
    middle = (good + bad) // 2
    record and test commits[middle]
    if it is bad:  bad = middle          # the first bad one is here or earlier
    else:          good = middle         # the first bad one is later
return commits[bad], tested
```
