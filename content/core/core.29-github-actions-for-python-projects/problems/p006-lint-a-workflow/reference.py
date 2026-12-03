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
