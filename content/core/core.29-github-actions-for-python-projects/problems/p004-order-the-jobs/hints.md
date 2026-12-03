## Hint 1

Imagine you are the scheduler: which jobs can you start right now? Which jobs can you start after those have finished?
What does it mean for the process when, at some moment, jobs are left but none of them can start? Check the names in
the `needs` lists **before** you start, so that a typo is reported as a typo and not as a cycle.

## Hint 2

```
for each job, for each needed name: if the name is not in jobs: raise ValueError naming job and name
remaining = {job: set(needs)}; done = set(); levels = []
while remaining:
    ready = sorted(j for j, needs in remaining.items() if needs <= done)
    if not ready: raise ValueError("cycle between jobs: " + ", ".join(sorted(remaining)))
    levels.append(ready); done |= set(ready); delete the ready jobs from remaining
return levels
```
