## Hint 1

Take the four rules one at a time and ask for each: is it a fact about the **whole workflow**, or about **one step**? The
whole-workflow rules need one look at the dict; the step rules need two loops (jobs, then steps with their number
starting at 1). For rule 2, which string method splits at the first `@` and still works when there is no `@`? For rule
3, which regular expression says "`echo`, then anything on the same line, then `${{`, optional spaces, `secrets.`"? For
rule 4, how many different shapes can the triggers have, and what do `list(...)` and `[...]` do with each?

## Hint 2

```
issues = []
on = wf.get("on", wf.get(True))
triggers = [on] if isinstance(on, str) else list(on or [])
if "permissions" not in wf: issues.append(MESSAGE_1)
for job, body in wf.get("jobs", {}).items():
    for n, step in enumerate(body.get("steps", []), start=1):
        action = step.get("uses")
        if action and not action.startswith("./"):
            name, _, ref = action.partition("@")
            if ref in ("main", "master", ""): issues.append(f"job {job!r} step {n}: {action} is not pinned ...")
            if name.startswith("actions/checkout"): has_checkout = True
        if re.search(r"\becho\b.*\$\{\{\s*secrets\.", step.get("run", "")): issues.append(...)
if "pull_request_target" in triggers and has_checkout: issues.append(MESSAGE_4)
return sorted(issues)
```
