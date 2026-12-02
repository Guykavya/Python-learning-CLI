## Hint 1

Read the loop line by line and ask of each line "what does this trust?": the `for` (trusts the model to finish), `tools[c.name]` (trusts the name), `**c.args` (trusts the arguments), `str(result)` into `messages` (trusts the content of files).

## Hint 2

Use the risk table of section 1.4 as a checklist: runaway loops and cost, invalid requests, acting outside scope, overreach, irreversible harm, manipulation, lost work, unexplained behaviour. Pick five, give each an example in this loop and the mechanism that fixes it.
