# Lint a workflow

`actionlint` finds syntax mistakes. **Policy** (least privilege, pinned actions, secrets in logs) is yours to check
(chapter section 6.5). Write

```python
lint_workflow(wf)
```

`wf` is a workflow as a dict. It returns a **sorted list of issue messages** (plain `sorted`, so it is ordered by
character codes), with one message for each finding. A clean workflow gives `[]`. The messages are compared **word for
word** by the tests, so copy them exactly. Four rules:

**Rule 1: no top-level permissions.** If the workflow dict has no key `"permissions"`, add

```text
no top-level permissions (the token gets the default rights)
```

Only the **workflow-level** key counts. A `permissions` key inside a job does **not** satisfy the rule (this model keeps
it simple). If the key is there, with any value (even `{}`), the rule is satisfied.

**Rule 2: an action that is not pinned.** For every step of every job (`wf["jobs"][job]["steps"]`, numbered from 1) that has a `uses` text
not starting with `./` (a local action), split it at the first `@` into the name and the reference. If the reference is
`main`, `master` or **missing/empty** (no `@`), add

```text
job 'JOB' step N: ACTION is not pinned (uses a moving branch)
```

where `JOB` is the job name (written with `repr`, so in single quotes), `N` the step number and `ACTION` the whole `uses`
text. Tags (`@v5`) and commit hashes pass: this rule only refuses moving **branches**.

**Rule 3: a secret printed with echo.** For every step whose `run` text contains the word `echo` followed, **on the same
line**, by `${{ secrets.` (spaces inside the markers are optional: `${{secrets.X}}` also counts), add

```text
job 'JOB' step N: a secret is printed with echo
```

A step gets this message once, even if several lines do it. Using a secret in `env:` or in `with:` is **not** flagged,
and neither is `echo` of something else.

**Rule 4: `pull_request_target` with a checkout.** Read the triggers from the `on` key: the text `"on"`, or the key
`True` (what PyYAML produces: accept both). The triggers are the text itself, the items of a list, or the keys of a dict.
If `pull_request_target` is among them **and** any step of any job uses an action whose name starts with
`actions/checkout` (any reference, even a pinned one), add

```text
pull_request_target together with a checkout (runs untrusted code with secrets)
```

Missing keys are fine: a workflow without `jobs`, a job without `steps`, a step without `uses` or `run`. Do not change
`wf`.

**Example**

```python
bad = {
    "on": ["pull_request_target"],
    "jobs": {"t": {"steps": [
        {"uses": "actions/checkout@main"},
        {"uses": "actions/setup-python@v6"},
        {"run": "echo ${{ secrets.TOKEN }}"},
    ]}},
}
lint_workflow(bad)
# ["job 't' step 1: actions/checkout@main is not pinned (uses a moving branch)",
#  "job 't' step 3: a secret is printed with echo",
#  'no top-level permissions (the token gets the default rights)',
#  'pull_request_target together with a checkout (runs untrusted code with secrets)']
lint_workflow({"on": "push", "permissions": {"contents": "read"}, "jobs": {}})   # []
```
