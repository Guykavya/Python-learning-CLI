## Hint 1

Take `changed = ["raw.csv"]`. Go through the dictionary **in the order it is written** (evaluate, train, features, prepare). Which
stage is the first one whose `deps` contain a changed file?

## Hint 2

A stage that runs adds its `outs` to `changed`, so stages after it (in the data flow) become eligible. But the `for` loop is already
past some of them. When does `progress` stay `False`, and what does `passes` count?

## Hint 3

```text
changed raw.csv:   pass 1: only prepare qualifies (evaluate, train, features do not see a changed dep yet)
                   pass 2: features   pass 3: train   pass 4: evaluate   pass 5: nothing -> stop (5 passes)
changed train.py:  pass 1: train       (evaluate comes BEFORE train in the dict)   pass 2: evaluate   pass 3: nothing
```
