## Approach

One pass over the dictionary collects the messages, and `sorted` puts them in a stable order at the end. The workflow-level
facts (permissions, triggers) need no loop. The step facts need two loops, with `enumerate(..., start=1)` for the
step number, because the message names the step the way a person counts, not the way Python indexes. The checkout fact
is collected inside the loop and used after it, because rule 4 depends on both the triggers and the steps.

`str.partition("@")` returns `(name, "@", ref)` or `(whole, "", "")` when there is no `@`, so an action without any
reference ends up with an empty `ref`, which is refused. The regular expression `\becho\b.*\$\{\{\s*secrets\.` is
"echo as a whole word, then anything (`.` does not cross a newline), then the opening markers and `secrets.`".

## Code

```python
import re


def lint_workflow(wf):
    issues = []
    on = wf.get("on", wf.get(True))
    triggers = [on] if isinstance(on, str) else list(on or [])
    if "permissions" not in wf:
        issues.append("no top-level permissions (the token gets the default rights)")
    uses_checkout = False
    for job_name, job in wf.get("jobs", {}).items():
        for number, step in enumerate(job.get("steps", []), start=1):
            where = f"job {job_name!r} step {number}"
            action = step.get("uses")
            if action and not action.startswith("./"):
                name, _, ref = action.partition("@")
                if ref in ("main", "master", ""):
                    issues.append(f"{where}: {action} is not pinned (uses a moving branch)")
                if name.startswith("actions/checkout"):
                    uses_checkout = True
            command = step.get("run", "")
            if re.search(r"\becho\b.*\$\{\{\s*secrets\.", command):
                issues.append(f"{where}: a secret is printed with echo")
    if "pull_request_target" in triggers and uses_checkout:
        issues.append("pull_request_target together with a checkout (runs untrusted code with secrets)")
    return sorted(issues)
```

## Complexity

O(total number of steps x length of the run texts).

## Another way

A real policy tool has many more rules (per-job permissions, `${{ github.event... }}` injected into `run:`, commit-hash
pinning) and reads the YAML with line numbers; `zizmor` is one such tool. A good design is a list of small rule
functions, each taking the workflow and returning messages, so that a new rule is a new function and the main function
only collects and sorts.
