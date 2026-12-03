## Hint 1

Read the lines one by one and keep a **state**: are you outside a block, in our part, in the base part (diff3),
or in their part? Each marker line only changes the state; every other line goes to the list of the current state.
At `>>>>>>>` the block is complete. What state must you be in when the text ends?

## Hint 2

```
state = "outside"; blocks = []
for line in text.splitlines():
    if state == "outside" and line starts with "<<<<<<<":  ours, theirs = [], []; state = "ours"
    elif state == "ours" and line starts with "|||||||":   state = "base"
    elif state in ("ours", "base") and line == "=======":  state = "theirs"
    elif state == "theirs" and line starts with ">>>>>>>": blocks.append((ours, theirs)); state = "outside"
    elif state == "ours":   ours.append(line)
    elif state == "theirs": theirs.append(line)
    elif state == "base":   pass
    else: (outside) keep the line
if state != "outside": raise ValueError
```

`resolve` runs the same loop, but writes `ours`, `theirs` or both into the output at each `>>>>>>>`.
