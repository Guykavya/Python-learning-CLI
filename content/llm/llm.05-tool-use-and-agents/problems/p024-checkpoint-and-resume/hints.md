## Hint 1

Draw a timeline for one call: *save "started"* → tool runs → *save "done" + result*. Where can a crash fall, and what does the checkpoint say in each case? Which case is the dangerous one, and what can you honestly tell the model about it?

## Hint 2

```text
finish_pending(state):
    last = index of the last assistant message; answered = ids of tool messages after it
    for each call c in it, not answered:
        if c.id in state.started: result = "interrupted: ... not retried", error
        else: started.append(c.id); save; result = run tool (Exception -> error)
        done.append(c.id); append tool message; save
loop: finish_pending; while no stop: limit check; reply; steps += 1; append assistant; no calls -> done; save; finish_pending
resume: load; if stop_reason: return; loop
```
