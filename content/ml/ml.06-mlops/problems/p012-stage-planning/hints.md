## Hint 1

Which stage must run before which? How do you find out, for a dependency path, which stage produces it?

## Hint 2

Build, for every stage, the set of stages it depends on. Then place stages one at a time: a stage is **ready** when all the stages it
depends on are already placed. If at some point nothing is ready but stages are left, what does that tell you?

## Hint 3

```text
producer[path] = stage that lists path in outs;  upstream[s] = {producer[d] for d in deps if d in producer}
order = []; repeat: ready = unplaced stages (in written order) with upstream <= placed; none ready -> cycle: ValueError
              else place the first ready stage
stale = {}; for s in order: if any path in deps+outs differs from the lock, or upstream[s] meets stale: add s
return [s for s in order if s in stale]
```
