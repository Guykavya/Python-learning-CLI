# Trace: job order and failures

This is a toy simulation of how a run treats jobs that `needs` each other (chapter sections 4.3 and 4.4). The jobs are
started **level by level**: a job is *ready* when every job it needs has a result. In one level the ready jobs are
handled in **sorted name order**. A job is **skipped** when a job it needs did not end in `success`, **unless** it is in
`ALWAYS` (a job with `if: always()`), which runs anyway. A job in `FAILS` ends in `failure` when it runs.

```python
JOBS = {
    "lint": [],
    "docs": [],
    "test": ["lint"],
    "build": ["lint", "test"],
    "cleanup": ["build"],
    "deploy": ["cleanup"],
}
FAILS = {"test"}
ALWAYS = {"cleanup"}

result = {}
level = 0
while len(result) < len(JOBS):
    level += 1
    ready = sorted(j for j in JOBS if j not in result and all(n in result for n in JOBS[j]))
    for job in ready:
        blocked = any(result[n] != "success" for n in JOBS[job])
        if blocked and job not in ALWAYS:
            result[job] = "skipped"
        elif job in FAILS:
            result[job] = "failure"
        else:
            result[job] = "success"
        print(f"level {level}: {job} -> {result[job]}")
print("failed:", sorted(j for j in result if result[j] == "failure"))
print("skipped:", sum(r == "skipped" for r in result.values()))
```

Predict every line the program prints, **without running it**. Think about `deploy`: it is not in `ALWAYS`, but what
is the result of the one job it needs?

**Example**: with `JOBS = {"a": [], "b": ["a"]}`, `FAILS = {"a"}` and `ALWAYS = set()` the program would print

```text
level 1: a -> failure
level 2: b -> skipped
failed: ['a']
skipped: 1
```

Write in `answer.txt` all the lines the program prints, in order (8 lines in all), exactly as it prints them.
